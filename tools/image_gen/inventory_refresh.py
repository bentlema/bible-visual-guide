"""Refresh a private inventory export atomically. No network writes."""
import argparse
from contextlib import contextmanager
import fcntl
import hashlib
import json
import os
from pathlib import Path
import sys
import tempfile
import time

sys.path.insert(0, str(Path(__file__).resolve().parent))
import inventory_view
import revision_sync


@contextmanager
def locked(directory):
    directory.mkdir(mode=0o700, exist_ok=True)
    if directory.stat().st_mode & 0o077 or any((p / ".git").exists()
                                              for p in (directory, *directory.parents)):
        raise ValueError("Use a private directory outside Git")
    with (directory / ".lock").open("a") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        yield


def publish(catalog, directory, archive):
    """Advance a private symlink only after both files and all checks succeed."""
    check = revision_sync.require
    check(catalog["render_authorized"] is False and catalog["publication_authorized"] is False)
    current = directory / "current"
    prior = {}
    if current.is_symlink():
        check(current.resolve().parent == directory)
        old = json.loads((current / "inventory.json").read_bytes())
        prior = evidence(old)
    else:
        check(not current.exists())
    revision_sync.refresh(catalog["characters"], archive)
    check(prior.items() <= evidence(catalog).items())
    catalog["approval_source"] = "verified-s3"
    raw = json.dumps(catalog, ensure_ascii=False, sort_keys=True,
                     separators=(",", ":"), allow_nan=False).encode()
    page = inventory_view.html(catalog).encode()
    name = hashlib.sha256(raw + b"\0" + page).hexdigest()
    dest = directory / name
    if not dest.exists():
        with tempfile.TemporaryDirectory(dir=directory) as tmp:
            folder = Path(tmp)
            (folder / "inventory.json").write_bytes(raw)
            (folder / "inventory.html").write_bytes(page)
            folder.rename(dest)
    check(not dest.is_symlink() and (dest / "inventory.json").read_bytes() == raw
          and (dest / "inventory.html").read_bytes() == page)
    if current.resolve() == dest:
        return False
    with tempfile.TemporaryDirectory(dir=directory) as tmp:
        link = Path(tmp) / "next"
        link.symlink_to(name)
        os.replace(link, current)
    return True


def evidence(catalog):
    return {v["asset_id"]: (v["sha256"], v["manifest_sha256"])
            for p in catalog["characters"] for v in p.get("approved_revisions", [])}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("directory", type=Path)
    parser.add_argument("--interval", type=int, default=0, help="Seconds, zero for one pass")
    args = parser.parse_args()
    if args.interval and args.interval < 60:
        parser.error("Minimum interval is 60 seconds")
    os.umask(0o077)
    directory = args.directory.resolve()
    while True:
        try:
            with locked(directory):
                archive = revision_sync.Archive(os.environ["GUIDE_INVENTORY_AWS_ACCOUNT"])
                changed = publish(json.loads(args.source.read_bytes()), directory, archive)
                print("Inventory updated" if changed else "Inventory current", flush=True)
        except Exception as error:
            parser.error(f"Refresh stopped ({type(error).__name__}). Check private evidence.")
        if not args.interval:
            return
        time.sleep(args.interval)


if __name__ == "__main__":
    main()
