"""Rebuild historical artwork in a fresh private directory, never a checkout."""
import argparse
import hashlib
import os
from pathlib import Path, PurePosixPath
import subprocess
import sys
import tempfile

import recover_s3_version as recovery
from recover_s3_version import git, require, ACCOUNT, BUCKET

# Direct execution puts scripts/ ahead of the standard library. After loading
# our helpers, keep scripts/queue.py out of concurrent.futures' imports.
if __name__ == "__main__":
    here = Path(__file__).resolve().parent
    sys.path[:] = [p for p in sys.path if Path(p).resolve() != here]

from concurrent.futures import ThreadPoolExecutor

SOURCE = "082f19aa1e82b9eea998bba90cdaac3cd615698f"
CATALOG = "6706f8c174a588cb655647cc5e2daffa124a10a1"


PCE_SHA256 = "ff6be20054adb077ab4e3ba27268a81ad9bf17fed02009393f5ce237f9c424e5"


def validate_text(name, data):
    # The immutable Scripture source predates UTF-8. Never transcode it.
    if name == "source/data/TEXT-PCE.txt":
        require(hashlib.sha256(data).hexdigest() == PCE_SHA256, "Immutable KJV PCE checksum mismatch")
        data.decode("cp1252")
    else:
        data.decode("utf-8")


def plan(commit, pool):
    git("merge-base", "--is-ancestor", commit, "refs/remotes/origin/main")
    require(git("rev-parse", commit+":docs/asset-layout.json").decode().strip() == CATALOG,
            "Unexpected historical catalog")
    catalog = recovery.protocol.parse(git("cat-file", "blob", CATALOG))["assets"]
    shards = git("ls-tree", "-r", "--name-only", commit, "--", "publication/migration").decode().splitlines()
    require(len(shards) == 16, "Expected final historical manifests")
    tasks, paths, keys, hashes = [], set(), set(), set()
    docs = pool.map(lambda path: recovery.pinned(commit, path), shards)
    for path, doc in zip(shards, docs):
        for row in doc["objects"]:
            entry = recovery.select(path, doc, row["key"])
            require(entry["key"] not in keys and entry["sha256"] not in hashes and row["paths"],
                    "Duplicate or empty mapping")
            keys.add(entry["key"])
            hashes.add(entry["sha256"])
            for name in row["paths"]:
                p = PurePosixPath(name)
                require(p.parts[0] in ("assets", "art-direction", "production")
                        and ".." not in p.parts and p.as_posix() == name and name not in paths
                        and all(catalog[name][field] == entry[field] for field in ("key", "sha256")),
                        "Unexpected path or catalog mapping")
                paths.add(name)
            tasks.append((entry, row["paths"]))
    require(paths == set(catalog) and len(paths) == 1247 and len(tasks) == 1236
            and sum(e["bytes"] for e, _ in tasks) == 3098025960, "Historical totals differ")
    return tasks


def restore(root, task):
    e, names = task
    dest = root/names[0]
    dest.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
    require(not dest.exists(), "Destination collision")
    with tempfile.TemporaryDirectory(dir=root) as tmp:
        partial = Path(tmp)/"download"
        meta = recovery.aws("s3api","get-object","--bucket",BUCKET,"--expected-bucket-owner",ACCOUNT,
                            "--key",e["key"],"--version-id="+e["version_id"],str(partial))
        require(meta["VersionId"] == e["version_id"] and meta["ContentLength"] == e["bytes"]
                and meta["ContentType"] == e["content_type"] and meta["ServerSideEncryption"] == "AES256"
                and partial.stat().st_size == e["bytes"]
                and hashlib.sha256(partial.read_bytes()).hexdigest() == e["sha256"], "Recovery mismatch")
        os.link(partial, dest)
    for name in names[1:]:
        other = root/name
        other.parent.mkdir(parents=True, exist_ok=True)
        os.link(dest, other)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--commit", required=True)
    parser.add_argument("--profile", choices=["admin"])
    args = parser.parse_args()
    require(recovery.match(recovery.protocol.SHA40,args.commit), "Full commit required")
    # Exercise the real worker pool in offline validation, before any AWS call.
    with ThreadPoolExecutor(max_workers=4) as pool:
        tasks = plan(args.commit, pool)
    print("Validated 1236 versions and 1247 paths", flush=True)
    if not args.profile:
        return
    home = Path.home().resolve()
    require(not any(os.environ.get(k) for k in recovery.AMBIENT)
            and not any((p/".git").exists() for p in (home,*home.parents)), "Unsafe environment")
    identity = recovery.aws("sts","get-caller-identity")
    require(identity["Arn"] == f"arn:aws:iam::{ACCOUNT}:user/bentlema", "Unexpected owner")
    os.umask(0o077)
    root = Path(tempfile.mkdtemp(prefix="visual-archive-",dir=home))
    print("Private directory",root,flush=True)
    # Export only the supporting text. Never populate the Git worktree with artwork.
    media = {name for _,names in tasks for name in names}
    git("merge-base","--is-ancestor",SOURCE,args.commit)
    entries = git("ls-tree","-rz",SOURCE).split(b"\0")
    with subprocess.Popen(["git","--no-replace-objects","cat-file","--batch"],
                          stdin=subprocess.PIPE,stdout=subprocess.PIPE) as proc:
        for raw in filter(None,entries):
            info, name = raw.split(b"\t",1)
            name = name.decode()
            if name in media:
                continue
            mode, kind, oid = info.split()
            require(mode in (b"100644",b"100755") and kind==b"blob" and not name.startswith("/")
                    and ".." not in name.split("/") and ".git" not in name.split("/"), "Unsafe entry")
            proc.stdin.write(oid+b"\n")
            proc.stdin.flush()
            actual, typ, size = proc.stdout.readline().split()
            require(actual==oid and typ==b"blob", "Unexpected Git object")
            data = proc.stdout.read(int(size))
            require(len(data)==int(size) and proc.stdout.read(1)==b"\n" and b"\0" not in data,
                    "Unexpected binary outside catalog")
            validate_text(name, data)
            dest = root/name
            dest.parent.mkdir(parents=True,exist_ok=True)
            with dest.open("xb") as f:
                f.write(data)
        proc.stdin.close()
        require(proc.wait()==0, "Text export failed")
    with ThreadPoolExecutor(max_workers=4) as pool:
        for count in range(0,len(tasks),16):
            list(pool.map(lambda task: restore(root,task),tasks[count:count+16]))
            print("Verified",min(count+16,len(tasks)),flush=True)
    print("PASS 1236 exact S3 versions, 1247 local artwork paths",flush=True)
    print("Open", root/"index.html")


if __name__ == "__main__":
    try:
        main()
    except subprocess.SubprocessError as exc:
        sys.exit(f"Restore stopped during {exc.cmd[0]} ({type(exc).__name__}).")
