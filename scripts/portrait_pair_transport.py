"""Private one-use mailboxes for a supervised pair on a shared host.

The foreground claimant consumes a signed request immediately before its native
tool call. Its native callback writes the exact original before returning a
receipt. File creation and durability are independent of coordinator polling.
"""
from contextlib import contextmanager
import fcntl
from datetime import datetime, timezone
import hashlib
import hmac
import json
import os
from pathlib import Path
import re
import secrets
import time
from tempfile import NamedTemporaryFile


def write_once(path, data):
    with NamedTemporaryFile(dir=path.parent, delete=False) as stream:
        temp = Path(stream.name)
        try:
            stream.write(data)
            stream.flush()
            os.fsync(stream.fileno())
            os.link(temp, path)
        finally:
            temp.unlink()
    handle = os.open(path.parent, os.O_RDONLY | os.O_DIRECTORY)
    try:
        os.fsync(handle)
    finally:
        os.close(handle)


def signed(value, key):
    if len(key) != 32:
        raise ValueError("Expected a 32-byte private claimant key")
    data = json.dumps(value, sort_keys=True, allow_nan=False).encode()
    return hmac.digest(key, data, "sha256").hex().encode() + b"\n" + data


def verified(path, key):
    tag, data = path.read_bytes().split(b"\n", 1)
    if not hmac.compare_digest(hmac.digest(key, data, "sha256").hex().encode(), tag):
        raise ValueError("Mailbox authentication failed")
    return json.loads(data)


class Return:
    def __init__(self, directory, request, key):
        self.directory = directory
        self.request = request
        self.key = key

    def done(self):
        return (self.directory / "receipt").exists() or expired(self.request["expires_at"])

    def result(self):
        if not (self.directory / "receipt").exists():
            raise TimeoutError("Original or originating outcome is unresolved")
        reply = verified(self.directory / "receipt", self.key)
        if reply["request"] != self.request or reply["outcome"] != "original-returned":
            raise ValueError("Ambiguous or mismatched native return")
        reply["original_bytes"] = (self.directory / "original").read_bytes()
        return reply


def expired(timestamp):
    deadline = datetime.fromisoformat(timestamp)
    if deadline.utcoffset() is None:
        raise ValueError("Expected a timezone-aware deadline")
    return datetime.now(timezone.utc) >= deadline


def submit(directory, key, slot, person, charge, row, expires_at):
    if not re.fullmatch("[0-9a-f]{32}", row["dispatch"]) or expired(expires_at):
        raise ValueError("Invalid or expired dispatch")
    target = Path(directory) / row["dispatch"]
    target.mkdir(mode=0o700)
    request = dict(slot=slot, session=row["session"], person=person, charge=charge,
                   dispatch=row["dispatch"], parameters=row["parameters"], expires_at=expires_at)
    write_once(target / "deadline", expires_at.encode())
    write_once(target / "request", signed(request, key))
    return Return(target, request, key)


@contextmanager
def gate(root):
    with (root / "dispatch.lock").open("a") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        yield


def suspend(root):
    root = Path(root)
    with gate(root):
        if not (root / "halted").exists():
            write_once(root / "halted", b"reconcile")


def take(directory, key, session, slot):
    directory = Path(directory)
    request = verified(directory / "request", key)
    if (request["session"] != session or request["slot"] != slot
            or request["dispatch"] != directory.name or expired(request["expires_at"])):
        raise ValueError("Wrong or expired claimant request")
    root = directory.parent.parent
    with gate(root):
        # The process can die after spending the global release but before
        # recording local consumption. Fence both slots until reconciliation.
        for marker in root.glob("release-*"):
            dispatch = marker.name.removeprefix("release-")
            records = list(root.glob(f"*/{dispatch}/consumed"))
            if len(records) != 1 or records[0].read_bytes() != marker.read_bytes():
                if not (root / "halted").exists():
                    write_once(root / "halted", b"incomplete foreground release")
                raise ValueError("Dispatch is suspended pending release reconciliation")
        unresolved = any(not (deadline.parent / "receipt").exists() and expired(deadline.read_text())
                         for deadline in root.glob("*/*/deadline"))
        if unresolved and not (root / "halted").exists():
            write_once(root / "halted", b"expired unresolved dispatch")
        if (root / "halted").exists() or expired(request["expires_at"]):
            raise ValueError("Dispatch is suspended or expired")
        # Keep one dispatch spent across both slot directories, including after
        # a receiver restart. A partial write may strand a charge for recovery.
        release = signed(request, key)
        write_once(root / ("release-" + request["dispatch"]), release)
        write_once(directory / "consumed", release)
        if expired(request["expires_at"]):
            write_once(root / "halted", b"release expired during durable publication")
            raise ValueError("Dispatch expired during release")
    return request


def complete(directory, key, metadata, original=None):
    try:
        _complete(directory, key, metadata, original)
    except BaseException:
        suspend(Path(directory).parent.parent)
        raise


def _complete(directory, key, metadata, original):
    directory = Path(directory)
    request = verified(directory / "consumed", key)
    if original is not None:
        if (type(original) is not bytes or not original or len(original) != metadata["bytes"]
                or hashlib.sha256(original).hexdigest() != metadata["sha256"]
                or metadata["outcome"] != "original-returned"):
            raise ValueError("Original or digest differs from native return")
        write_once(directory / "original", original)
    elif metadata["outcome"] == "original-returned":
        raise ValueError("Missing original bytes")
    if metadata["outcome"] != "original-returned":
        suspend(directory.parent.parent)
    write_once(directory / "receipt", signed({**metadata, "request": request,
               "dispatch": request["dispatch"]}, key))


def challenge(directory, key, slot, execution, session):
    directory.mkdir(mode=0o700, exist_ok=False)
    value = dict(slot=slot, execution=execution, session=session,
                 nonce=secrets.token_hex(32), issued=time.time())
    write_once(directory / "challenge", signed(value, key))


def attest(directory, key, slot, execution, session):
    value = verified(directory / "challenge", key)
    if [value[k] for k in ("slot", "execution", "session")] != [slot, execution, session]:
        raise ValueError("Unexpected claimant identity")
    if not 0 <= time.time() - value["issued"] <= 300:
        raise ValueError("Stale challenge")
    write_once(directory / "attestation", signed({"received": value}, key))


def consume_attestation(directory, key, slot, execution, session):
    value = verified(directory / "challenge", key)
    result = verified(directory / "attestation", key)
    if (result != {"received": value} or not 0 <= time.time() - value["issued"] <= 300
            or [value[k] for k in ("slot", "execution", "session")] != [slot, execution, session]):
        raise ValueError("Stale or mismatched claimant attestation")
    write_once(directory / "verified", signed(value, key))


def main():
    """Foreground bridge. Secret files remain outside the repository and are never printed."""
    import argparse
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("operation", choices=("attest", "take", "return", "uncertain"))
    parser.add_argument("directory", type=Path)
    parser.add_argument("secret_file", type=Path)
    parser.add_argument("--session")
    parser.add_argument("--slot")
    parser.add_argument("--execution")
    parser.add_argument("--metadata", type=Path)
    parser.add_argument("--original", type=Path)
    args = parser.parse_args()
    if args.operation in {"attest", "take"}:
        key = args.secret_file.read_bytes()
    if args.operation == "attest":
        attest(args.directory, key, args.slot, args.execution, args.session)
        return
    if args.operation == "take":
        request = take(args.directory, key, args.session, args.slot)
        print(json.dumps(request, ensure_ascii=False))
        return
    try:
        key = args.secret_file.read_bytes()
        metadata = json.loads(args.metadata.read_text())
        if args.operation == "return":
            complete(args.directory, key, metadata, args.original.read_bytes())
        else:
            if metadata["outcome"] == "original-returned":
                raise ValueError("Uncertain receipt cannot claim an original")
            complete(args.directory, key, metadata)
    except BaseException:
        suspend(args.directory.parent.parent)
        raise


if __name__ == "__main__":
    main()
