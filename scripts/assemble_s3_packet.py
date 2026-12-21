"""Owner-local reconstruction of the released comparison. No publication or generation."""
import argparse
import os
from pathlib import Path
import subprocess
import tempfile

import production_batch as batch
import recover_s3_version as recovery
import s3_numbers_keys as keys
from s3_numbers_packet import pinned, qualification, verify_saved, require


def prepare(commit):
    scope = batch.SCOPE
    base = Path(batch.BASE)
    require(recovery.git("rev-parse", "HEAD").decode().strip() == commit
            and recovery.git("rev-parse", "refs/remotes/origin/main").decode().strip() == commit,
            "Expected the reviewed guide main checkpoint")
    batch.release(lambda name: pinned(Path(name), commit))
    rows = qualification(scope)
    require(tuple(rows) == batch.PEOPLE and not (Path(batch.KEYS)/"asset-plan.json").exists()
            and not (Path(batch.KEYS)/"receipt.json").exists(), "Unexpected roster or existing plan")
    entries = []
    # Complete all metadata checks before the first S3 read.
    for person in rows:
        path = base/"receipts"/(person+".json")
        pinned(path, commit)
        pinned(base/"charges"/(person+".json"), commit)
        original = verify_saved(base, person)
        recovery.select(str(path), recovery.pinned(commit,str(path)),original["key"])
        entries.append((person,str(path),original["key"]))
    return entries


def assemble(commit):
    entries = prepare(commit)
    home = Path.home().resolve(strict=True)
    require(not any((d/".git").exists() for d in (home, *home.parents)), "Home inside Git")
    private = Path(tempfile.mkdtemp(prefix="visual-comparison-",dir=home))
    print("Private scratch", private, flush=True)
    source = private/"members"
    source.mkdir(mode=0o700)
    for person,path,key in entries:
        original = recovery.recover(commit,path,key)
        original.rename(source/(person+".png"))
        original.parent.rmdir()
    output = private/"review"
    plan = keys.build(batch.SCOPE,commit,source,output)
    print("Prepared metadata only",plan)
    print("Private preview",output/"preview.png")
    return plan


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--commit", required=True)
    parser.add_argument("--profile", required=True, choices=["admin"])
    args = parser.parse_args()
    os.umask(0o077)
    try:
        assemble(args.commit)
    except (ValueError, KeyError, OSError, TypeError, subprocess.SubprocessError) as exc:
        raise SystemExit("Assembly stopped. Preserve scratch. " + (str(exc) if type(exc) is ValueError
                                                                 else type(exc).__name__))
