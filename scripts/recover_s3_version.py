"""Owner-only recovery of one version from a reviewed guide main commit.

Run from the guide root after fetching origin/main. Supply a full commit SHA,
a repository-relative receipt path, and its exact S3 key. The checkout may be
newer than the receipt. The command never selects a mutable latest version.
"""
import argparse
import hashlib
import os
from pathlib import Path
import re
import shutil
import stat
import subprocess
import sys
import tempfile

import production_asset_protocol as protocol
from production_asset_protocol import ACCOUNT, BUCKET, REGION, match, require

MANIFEST = re.compile(r"publication/migration/([a-f0-9]{8,40})/([a-z0-9-]+)-[0-9]{3}\.json")
SCOPE = r"[0-9]{8}-numbers-[a-z0-9-]+"
PORTRAIT = re.compile(rf"production/portraits/({SCOPE})/receipts/([a-z0-9-]+)\.json")
COMPARISON = re.compile(rf"production/portraits/keys/({SCOPE})/receipt\.json")
TYPES = {".png":"image/png", ".jpg":"image/jpeg", ".jpeg":"image/jpeg",
         ".svg":"image/svg+xml", ".gif":"image/gif", ".webp":"image/webp"}
AMBIENT = ("AWS_ACCESS_KEY_ID", "AWS_SECRET_ACCESS_KEY", "AWS_SESSION_TOKEN",
           "AWS_SECURITY_TOKEN", "AWS_ROLE_ARN", "AWS_WEB_IDENTITY_TOKEN_FILE",
           "AWS_CONTAINER_CREDENTIALS_FULL_URI", "AWS_CONTAINER_CREDENTIALS_RELATIVE_URI",
           "AWS_SHARED_CREDENTIALS_FILE", "AWS_CONFIG_FILE", "AWS_DEFAULT_PROFILE")


def git(*args):
    env = {k:v for k,v in os.environ.items() if not k.startswith(("AWS_", "GIT_"))}
    env.update(GIT_LITERAL_PATHSPECS="1", GIT_NO_LAZY_FETCH="1", GIT_TERMINAL_PROMPT="0")
    return subprocess.check_output(["git","--no-replace-objects",*args], env=env,
                                   timeout=30, stderr=subprocess.DEVNULL)


def pinned(commit, path):
    require(match(protocol.SHA40, commit) and any(p.fullmatch(path) for p in
            (MANIFEST, PORTRAIT, COMPARISON)), "Invalid commit or receipt path")
    require(git("rev-parse", "--show-prefix").strip() == b"", "Run from the guide root")
    require(git("rev-parse","--verify",commit+"^{commit}").decode().strip() == commit,
            "Use an exact commit")
    git("merge-base","--is-ancestor",commit,"refs/remotes/origin/main")
    entry = git("ls-tree","-z",commit,"--",path)
    require(entry.startswith(b"100644 blob ") and entry.endswith(b"\t"+path.encode()+b"\0"),
            "Expected a regular tracked receipt")
    blob = entry.split(b"\t",1)[0].split()[2].decode()
    require(int(git("cat-file","-s",blob)) <= 1024*1024, "Oversized receipt")
    return protocol.parse(git("cat-file","blob",blob))


def one(rows, key):
    matches = [row for row in rows if row["key"] == key]
    require(len(matches) == 1, "Expected exactly one matching key")
    return matches[0]


def select(path, doc, key):
    require(type(doc["schema"]) is int and doc["schema"] == 1, "Unsupported receipt")
    require(len(key) <= 1024 and re.fullmatch(
        r"(?:[a-z0-9]+(?:-[a-z0-9]+)*/)+v(?!000)[0-9]{3}/[a-z]+\.[a-z]+", key),
        "Invalid asset key")
    extension = Path(key).suffix
    shard, portrait, packet = (p.fullmatch(path) for p in (MANIFEST, PORTRAIT, COMPARISON))
    if shard:
        require(doc["bucket"] == BUCKET and match(protocol.SHA40, doc["source_commit"])
                and doc["source_commit"].startswith(shard[1])
                and match(protocol.SHA40, doc["catalog_blob"])
                and key.startswith(shard[2]+"/"), "Wrong manifest or bucket")
        asset = one(doc["objects"], key)
        size, mime = asset["bytes"], asset["media_type"]
    elif portrait:
        asset = doc["original"]
        require(asset["backend"] == "s3" and doc["person_id"] == portrait[2]
                and doc["dispatch_id"] == f"{portrait[1]}-{portrait[2]}-v1"
                and key.startswith(f"people/individuals/{portrait[2]}/")
                and key.endswith("/original.png"), "Wrong portrait")
        evidence, source = doc["verification"], doc["charge_sha256"]
        size, mime = asset["bytes"], asset["content_type"]
    else:
        require(packet and doc["scope"] == packet[1]
                and key.startswith(f"people/comparison-keys/numbers/{packet[1]}/"),
                "Wrong comparison packet")
        asset = one(doc["assets"], key)
        evidence, source = asset["verification"], doc["asset_plan_sha256"]
        size, mime = asset["size"], asset["content_type"]
    require(asset["key"] == key and protocol.valid_version(asset["version_id"])
            and match(protocol.SHA64,asset["sha256"]) and type(size) is int
            and 0 < size <= protocol.MAX_SIZE and extension in TYPES and TYPES[extension] == mime,
            "Invalid version, hash, size or type")
    expected = dict(bucket=BUCKET, key=key, version_id=asset["version_id"],
                    sha256=asset["sha256"], bytes=size, content_type=mime)
    if not shard:
        require(asset["bucket"] == BUCKET and match(protocol.SHA64,source)
                and evidence["status"] == "verified" and evidence["unversioned_head_denied"] is True
                and evidence["account"] == ACCOUNT and evidence["region"] == REGION
                and evidence["role"] == "VisualBibleProductionVerifier"
                and evidence["encryption"] == "AES256" and evidence["source_sha256"] == source
                and all(type(evidence[k]) is type(v) and evidence[k] == v for k,v in expected.items()),
                "Receipt lacks matching version verification")
    return expected


def aws(*args):
    env = {k:v for k,v in os.environ.items() if not k.startswith("AWS_")}
    env.update(AWS_EC2_METADATA_DISABLED="true", AWS_IGNORE_CONFIGURED_ENDPOINT_URLS="true")
    raw = subprocess.check_output(["aws","--profile","admin","--region",REGION,
                                   "--no-cli-pager","--output","json",*args],
                                  env=env, timeout=120, stderr=subprocess.DEVNULL)
    return protocol.parse(raw)


def recover(commit, path, key):
    require(not any(os.environ.get(k) for k in AMBIENT), "Unset ambient AWS credentials and overrides")
    expected = select(path, pinned(commit, path), key)
    home = Path.home().resolve(strict=True)
    root = Path.cwd().resolve()
    require(not home.is_relative_to(root) and all(not os.path.lexists(p/".git")
            for p in (home, *home.parents)), "Recovery home must be outside Git")
    caller = aws("sts", "get-caller-identity")
    require(caller["Account"] == ACCOUNT and caller["Arn"] == f"arn:aws:iam::{ACCOUNT}:user/bentlema",
            "Unexpected admin identity")
    folder = Path(tempfile.mkdtemp(dir=home, prefix="visual-bible-recovery-"))
    try:
        partial = folder / ".partial"
        metadata = aws("s3api","get-object","--bucket",BUCKET,"--expected-bucket-owner",ACCOUNT,
                       "--key",key,"--version-id="+expected["version_id"],str(partial))
        info = partial.lstat()
        require(stat.S_ISREG(info.st_mode) and info.st_nlink == 1
                and info.st_size == expected["bytes"] and metadata["ContentLength"] == expected["bytes"]
                and metadata["VersionId"] == expected["version_id"]
                and metadata["ServerSideEncryption"] == "AES256"
                and metadata["ContentType"] == expected["content_type"]
                and hashlib.sha256(partial.read_bytes()).hexdigest() == expected["sha256"],
                "Version readback failed integrity checks")
        partial.chmod(0o600)
        return partial.rename(folder / ("recovered" + Path(key).suffix))
    except BaseException:
        shutil.rmtree(folder)
        raise


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--profile", required=True, choices=["admin"])
    for arg in ("commit","receipt","key"):
        parser.add_argument("--"+arg, required=True)
    args = parser.parse_args()
    os.umask(0o077)
    try:
        result = recover(args.commit, args.receipt, args.key)
    except (ValueError, TypeError, KeyError, OSError, subprocess.SubprocessError) as exc:
        # Never include CLI error bodies, request details or image bytes.
        print("Recovery failed:", str(exc) if type(exc) is ValueError else type(exc).__name__,
              file=sys.stderr)
        return 1
    print("PASS: exact version, byte count, SHA-256, MIME type and AES256 verified.")
    print("Private file:", result)
    return 0


if __name__ == "__main__":
    sys.exit(main())
