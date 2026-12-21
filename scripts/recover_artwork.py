"""Recover one private S3 version by exact historical repository-relative path."""
import argparse
import os
import subprocess
import sys

import recover_s3_version as recovery
from recover_s3_version import git, require
from restore_historical_gallery import CATALOG

COMMIT = "4b458714bdddceaa1847b5c3b45dcd0b5a696b40"


def resolve(name):
    """Use only the pinned catalog and shards. Never open the supplied path."""
    require(git("rev-parse", COMMIT + ":docs/asset-layout.json").decode().strip() == CATALOG,
            "Unexpected historical catalog")
    assets = recovery.protocol.parse(git("cat-file", "blob", CATALOG))["assets"]
    require(name in assets, "Expected an exact historical artwork path")
    target = assets[name]
    shards = git("ls-tree", "-r", "--name-only", COMMIT, "--",
                 "publication/migration").decode().splitlines()
    require(len(set(shards)) == len(shards) == 16, "Expected final historical manifests")
    matches = []
    for shard in shards:
        doc = recovery.pinned(COMMIT, shard)
        for row in doc["objects"]:
            if name in row["paths"] or row["key"] == target["key"]:
                entry = recovery.select(shard, doc, row["key"])
                require(row["paths"].count(name) == 1
                        and all(entry[k] == target[k] for k in ("key", "sha256")),
                        "Historical path and manifest disagree")
                matches.append((shard, entry["key"]))
    require(len(matches) == 1, "Expected one historical mapping")
    return matches[0]


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--profile", required=True, choices=["admin"])
    parser.add_argument("path", metavar="PATH")
    args = parser.parse_args(argv)
    os.umask(0o077)
    try:
        shard, key = resolve(args.path)
        result = recovery.recover(COMMIT, shard, key)
    except (ValueError, TypeError, KeyError, OSError, subprocess.SubprocessError) as exc:
        print("Recovery failed:", str(exc) if type(exc) is ValueError else type(exc).__name__,
              file=sys.stderr)
        return 1
    print("PASS: exact version, byte count, SHA-256, MIME type and AES256 verified.")
    print("Private file:", result)
    return 0


if __name__ == "__main__":
    sys.exit(main())
