"""Assemble a private, partial Git snapshot for production_batch_reader.prepare only.

Input is metadata from the authenticated publisher Git Data API. Never use this
partial object store for history checks or publishing. See docs/S3-BATCH-READER.md.
"""
import argparse
from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess


def require(condition):
    if not condition:
        raise ValueError("Invalid publisher snapshot")


def oid(value):
    require(re.fullmatch("[0-9a-f]{40}", value))
    return value


def commit_bytes(commit):
    # GitHub normalizes timestamps to UTC and may omit a final newline.
    # Accept only a serialization with the original Git object ID.
    expected = oid(commit["sha"])
    prefix = "tree " + oid(commit["tree"]["sha"]) + "\n"
    prefix += "".join("parent " + oid(p["sha"]) + "\n" for p in commit["parents"])
    for field in ("author", "committer"):
        person = commit[field]
        stamp = datetime.strptime(person["date"], "%Y-%m-%dT%H:%M:%SZ")
        seconds = int(stamp.replace(tzinfo=timezone.utc).timestamp())
        prefix += f"{field} {person['name']} <{person['email']}> {seconds} +0000\n"
    for hour in range(-12, 15):
        for minute in ("00", "30", "45"):
            header = prefix.replace("+0000\n", f"{hour:+03d}{minute}\n")
            for end in ("", "\n"):
                data = (header + "\n" + commit["message"] + end).encode()
                if hashlib.sha1(f"commit {len(data)}\0".encode() + data).hexdigest() == expected:
                    return data
    raise ValueError("Cannot reproduce Git commit. Use an authenticated checkout.")


def assemble(source, dest, head, issuers):
    head = oid(head)
    require(len(issuers) == 8 and len(set(issuers)) == 8)
    require(not any(k in os.environ for k in ("GIT_DIR", "GIT_WORK_TREE", "GIT_OBJECT_DIRECTORY",
                                               "GIT_INDEX_FILE", "GIT_COMMON_DIR")))
    require(not any((p / ".git").exists() for p in (source.resolve(), *source.resolve().parents)))
    dest = dest.resolve()
    require(all(not (p / ".git").exists() for p in (dest, *dest.parents)))
    dest.mkdir(mode=0o700)

    def git(*args, data=None):
        return subprocess.check_output(["git", "--no-replace-objects", "-C", str(dest), *args],
                                       input=data).strip()

    git("init", "--quiet", "--object-format=sha1")
    for rev in sorted({head, *map(oid, issuers)}):
        doc = json.loads((source / (rev + ".json")).read_bytes())
        commit, tree = doc["commit"], doc["tree"]
        require(commit["sha"] == rev and tree["truncated"] is False)
        require(tree["sha"] == commit["tree"]["sha"])
        groups = {}
        for entry in tree["tree"]:
            parent, _, name = entry["path"].rpartition("/")
            require(name not in ("", ".", "..") and "\0" not in name)
            line = f"{entry['mode']} {entry['type']} {oid(entry['sha'])}\t{name}\0"
            groups.setdefault(parent, []).append(line.encode())
        for entry in [dict(path="", sha=tree["sha"])] + [
                item for item in tree["tree"] if item["type"] == "tree"]:
            result = git("mktree", "-z", "--missing", data=b"".join(groups[entry["path"]]))
            require(result.decode() == entry["sha"])
        data = commit_bytes(commit)
        require(git("hash-object", "-w", "-t", "commit", "--stdin", data=data).decode() == rev)

    for item in (source / "blobs").iterdir():
        require(item.is_file() and not item.is_symlink() and item.stat().st_size <= 524288)
        require(git("hash-object", "-w", "--stdin", data=item.read_bytes()).decode() == oid(item.name))
    git("update-ref", "HEAD", head)
    require(git("rev-parse", "HEAD").decode() == head)
    require(git("show", "HEAD:releases/batch-reader.json"))
    scripts = dest / "scripts"
    scripts.mkdir(mode=0o700)
    for path in git("ls-tree", "-r", "--name-only", head, "scripts").decode().splitlines():
        if re.fullmatch(r"scripts/(?!test_)[a-zA-Z0-9_]+\.py", path):
            require(git("ls-tree", head, "--", path).startswith((b"100644 blob ", b"100755 blob ")))
            data = subprocess.check_output(["git", "--no-replace-objects", "-C", str(dest),
                                            "show", head + ":" + path])
            (dest / path).write_bytes(data)


if __name__ == "__main__":
    os.umask(0o077)
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("dest", type=Path)
    parser.add_argument("head")
    parser.add_argument("issuers", nargs=8)
    args = parser.parse_args()
    assemble(args.source, args.dest, args.head, args.issuers)
    print("Verified private snapshot for offline preparation only.")
