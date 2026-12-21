"""Owner-local copy of the final Sihon–Agag packet. No supplied inventory or keys.

Default offline. Fetch origin/main, inspect the inventory and pin the reviewed SHA.
Use --reconcile --profile admin --commit SHA for an S3 read-only check. Replace
--reconcile with --apply to create only missing keys. Keep other writers stopped.
After any interruption, examine the private report and reconcile before resuming.
Exit 0 complete, 2 pending/missing, 1 inconsistent or uncertain.
"""
import argparse
import base64
import json
import os
from pathlib import Path
import re
import struct
import subprocess
import sys
import tempfile

if __name__ == "__main__":
    sys.dont_write_bytecode = True

import check_s3_boundary as boundary
from check_s3_boundary import git, require, sha

ACCOUNT = "123082034440"
REGION = "us-west-2"
BUCKET = f"bible-visual-guide-assets-{ACCOUNT}-{REGION}-an"
MAIN = "refs/remotes/origin/main"
AMBIENT = ("AWS_ACCESS_KEY_ID", "AWS_SECRET_ACCESS_KEY", "AWS_SESSION_TOKEN",
           "AWS_SECURITY_TOKEN", "AWS_ROLE_ARN", "AWS_WEB_IDENTITY_TOKEN_FILE",
           "AWS_DEFAULT_PROFILE", "AWS_CONTAINER_CREDENTIALS_FULL_URI",
           "AWS_CONTAINER_CREDENTIALS_RELATIVE_URI")


def tip(ref):
    return git("rev-parse", "--verify", ref + "^{commit}").decode().strip()


def aws(service, action, *params):
    env = dict(os.environ, AWS_MAX_ATTEMPTS="1", AWS_RETRY_MODE="standard",
               AWS_IGNORE_CONFIGURED_ENDPOINT_URLS="true", AWS_EC2_METADATA_DISABLED="true")
    cmd = ["aws", "--profile", "admin", "--region", REGION, "--no-cli-pager",
           "--no-cli-auto-prompt", "--output", "json", service, action, *params]
    result = subprocess.run(cmd, env=env, capture_output=True, timeout=150)
    require(result.returncode == 0, f"AWS {action} failed")
    return json.loads(result.stdout)


def s3(action, *args):
    return aws("s3api", action, "--bucket", BUCKET, "--expected-bucket-owner", ACCOUNT, *args)


def prior_versions():
    prior = {}
    for path in boundary.tree(boundary.RECONCILED):
        if path.startswith(boundary.MANIFEST):
            shard = json.loads(git("show", boundary.RECONCILED + ":" + path))
            prior.update((obj["key"], obj["version_id"]) for obj in shard["objects"])
    require(len(prior) == 1218, "Unexpected historical version count")
    return prior


def versions(prior, targets, prefix=None):
    """Reject ambiguous histories, including delete markers hiding earlier objects."""
    # AWS CLI combines all service pages when --output json is in use.
    options = ["--prefix", prefix] if prefix else []
    page = s3("list-object-versions", *options)
    require(not page.get("NextToken") and not page.get("IsTruncated"),
            "Incomplete version listing")
    require(not any(x["Key"] in targets for x in page.get("DeleteMarkers", [])),
            "Target has a delete marker")
    seen = {}
    for x in page.get("Versions", []):
        key = x["Key"]
        if key in targets or (key in prior and x["IsLatest"]):
            require(key not in seen and x["IsLatest"] is True and x["VersionId"]
                    and x["VersionId"] != "null", "Ambiguous version history")
            seen[key] = x["VersionId"]
    require(all(seen.get(k) == v for k, v in prior.items()), "Baseline version missing or changed")
    return {k: seen[k] for k in targets if k in seen}


def dimensions(data, mime):
    if mime == "image/png" and data.startswith(b"\x89PNG\r\n\x1a\n\0\0\0\rIHDR"):
        return struct.unpack(">II", data[16:24])
    if mime == "image/jpeg" and data.startswith(b"\xff\xd8"):
        pos = 2
        while pos + 9 <= len(data) and data[pos] == 255:
            if data[pos+1] in (192, 193, 194):
                height, width = struct.unpack(">HH", data[pos+5:pos+9])
                return width, height
            pos += 1 if data[pos+1] == 255 else 2 + int.from_bytes(data[pos+2:pos+4], "big")
    raise ValueError("Unexpected image header")


def one(row, version, commit, work, report):
    key = row["key"]
    data = git("cat-file", "blob", row["git_blob"])
    require(len(data) == row["bytes"] and sha(data) == row["sha256"], "Git bytes changed")
    mime = {".png":"image/png", ".jpg":"image/jpeg"}[Path(key).suffix]
    width, height = dimensions(data, mime)
    require(width and height, "Empty image")
    checksum = base64.b64encode(bytes.fromhex(row["sha256"])).decode("ascii")
    if version is None:
        require(tip(MAIN) == commit and not versions({}, {key}, key), "Ref or key changed")
        source = work / "upload"
        source.write_bytes(data)
        print("Single conditional PUT", key, flush=True)
        put = s3("put-object", "--key", key, "--body", str(source), "--if-none-match", "*",
                 "--content-type", mime, "--server-side-encryption", "AES256",
                 "--checksum-sha256", checksum)
        source.unlink()
        require(put.get("ChecksumSHA256") == checksum and put.get("ServerSideEncryption") == "AES256",
                "Unexpected PUT response")
        version = put.get("VersionId")
    require(isinstance(version, str) and version != "null"
            and re.fullmatch(r"[A-Za-z0-9._~+/=-]{1,1024}", version), "Missing exact version")
    expected = dict(VersionId=version, ChecksumSHA256=checksum, ServerSideEncryption="AES256",
                    ContentLength=len(data), ContentType=mime)
    args = ["--key", key, "--checksum-mode", "ENABLED"]
    head = s3("head-object", *args)
    require(all(head.get(k) == v for k,v in expected.items()), "Current HEAD mismatch")
    dest = work / "readback"
    meta = s3("get-object", *args, f"--version-id={version}", str(dest))
    remote = dest.read_bytes()
    dest.unlink()
    require(all(meta.get(k) == v for k,v in expected.items()) and remote == data
            and sha(remote) == row["sha256"], "Exact-version readback failed")
    receipt = dict(row, commit=commit, bucket=BUCKET, version_id=version, media_type=mime,
                   width=width, height=height, paths=[row["path"]], encryption="AES256")
    report.write(json.dumps(receipt, sort_keys=True)+"\n")
    report.flush()
    os.fsync(report.fileno())
    print("Verified", key, flush=True)
    return version


def write(path, obj):
    with path.open("x") as f:
        json.dump(obj, f, indent=2, sort_keys=True)
        f.write("\n")
        f.flush()
        os.fsync(f.fileno())


def transfer(inventory, out, apply):
    commit, rows = inventory["commit"], inventory["images"]
    targets = {row["key"] for row in rows}
    prior = prior_versions()
    require(len(targets) == len(rows) == 18 and targets.isdisjoint(prior), "Invalid approved delta")
    identity = aws("sts", "get-caller-identity")
    require(identity["Account"] == ACCOUNT and identity["Arn"] == f"arn:aws:iam::{ACCOUNT}:user/bentlema",
            "Unexpected caller")
    require(s3("get-bucket-versioning").get("Status") == "Enabled", "Versioning required")
    current = versions(prior, targets)
    write(out/"inventory.json", inventory)
    # Verify every existing target before creating any. No fallback from failed reads to PUT.
    with tempfile.TemporaryDirectory(dir=out) as tmp, (out/"verified.jsonl").open("x") as log:
        for row in sorted(rows, key=lambda r: r["key"] not in current):
            key = row["key"]
            if key in current or apply:
                current[key] = one(row, current.get(key), commit, Path(tmp), log)
    require(versions(prior, targets) == current and tip(MAIN) == commit, "Boundary changed during check")
    if targets != current.keys():
        write(out/"missing.json", sorted(targets-current.keys()))
        print("Remaining targets", len(targets)-len(current))
        return 2
    write(out/"complete.json", dict(schema=1, mode="apply" if apply else "reconcile",
          source_commit=commit, bucket=BUCKET, verified=18, bytes=inventory["bytes"],
          inventory_sha256=sha((out/"inventory.json").read_bytes()),
          verified_sha256=sha((out/"verified.jsonl").read_bytes())))
    print("PASS 18 exact versions verified. Keep the reports private for independent reconciliation.")
    return 0


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--apply", action="store_true")
    mode.add_argument("--reconcile", action="store_true")
    parser.add_argument("--commit")
    parser.add_argument("--profile", choices=["admin"])
    a = parser.parse_args(argv)
    if not (a.apply or a.reconcile):
        return boundary.main()
    require(a.profile == "admin" and a.commit and re.fullmatch("[0-9a-f]{40}", a.commit),
            "Supply --profile admin and --commit with the full reviewed SHA")
    require(not any(os.getenv(k) for k in AMBIENT) and os.getenv("AWS_PROFILE", "admin") == "admin",
            "Remove ambient AWS credentials and conflicting profiles")
    require(tip("HEAD") == tip(MAIN) == a.commit and not git("status", "--porcelain"),
            "Use a clean full checkout of the reviewed origin/main")
    inventory = boundary.inspect(a.commit)
    if inventory["status"] != "ready_for_migration_review":
        print(json.dumps(inventory, indent=2))
        return 2
    home = Path.home().resolve()
    root = Path(git("rev-parse", "--show-toplevel").decode().strip()).resolve()
    require(not home.is_relative_to(root) and not any((p/".git").exists() for p in (home,*home.parents)),
            "Home report directory would be inside a Git repository")
    os.umask(0o077)
    out = Path(tempfile.mkdtemp(prefix="visual-boundary-", dir=home))
    print("Private report directory", out, flush=True)
    return transfer(inventory, out, a.apply)


if __name__ == "__main__":
    try:
        sys.exit(main())
    except (Exception, KeyboardInterrupt) as exc:
        print("Stopped.", str(exc) if type(exc) is ValueError else type(exc).__name__,
              "Reconcile any uncertain S3 outcome with --reconcile before resuming.", file=sys.stderr)
        sys.exit(1)
