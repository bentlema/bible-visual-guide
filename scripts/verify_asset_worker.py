"""Verify one private asset upload using an attached short-lived worker identity."""
import argparse
import base64
import hashlib
import json
from pathlib import Path
import subprocess
import tempfile
import uuid

ACCOUNT = "123082034440"
ROLE = "VisualBibleAssetWorker"
BUCKET = "bible-visual-guide-assets-123082034440-us-west-2-an"
REGION = "us-west-2"
COMMIT = "351d64478f35c287cb4ab43b6a97183c6f032aef"
PATH = "production/portraits/originals/isaac.png"
SHA256 = "d14e6caac11842b9a22aa19d31d7cced7c53c9f07d2a28206ac7b01de0745630"
SIZE = 3652784
PRODUCTION_KEY = "people/individuals/isaac/adult/v001/original.png"


def require(condition, message):
    if not condition:
        raise SystemExit(message)


def command(*args):
    return subprocess.run(args, check=True, capture_output=True).stdout


def verify(repo, profile=None):
    """Test the worker role, never an admin or Terraform role."""
    def aws_args(*args):
        prefix = ["aws", "--region", REGION, "--no-cli-pager", "--output", "json"]
        if profile:
            prefix += ["--profile", profile]
        return prefix + list(args)

    def aws(*args):
        return json.loads(command(*aws_args(*args)))

    ident = aws("sts", "get-caller-identity")
    require(ident["Account"] == ACCOUNT and
            ident["Arn"].startswith(f"arn:aws:sts::{ACCOUNT}:assumed-role/{ROLE}/"),
            "Expected the dedicated hosted-worker identity. No write performed.")
    data = command("git", "-C", str(repo), "show", f"{COMMIT}:{PATH}")
    digest = hashlib.sha256(data)
    require(len(data) == SIZE and digest.hexdigest() == SHA256, "Incorrect input fixture")
    key = f"system/worker-tests/{uuid.uuid4()}/isaac.png"
    opts = ["--bucket", BUCKET, "--expected-bucket-owner", ACCOUNT]
    # A read-only negative check, without reading or modifying a production object.
    denied = subprocess.run(aws_args("s3api", "head-object", *opts,
                                    "--key", PRODUCTION_KEY), capture_output=True)
    require(denied.returncode != 0 and
            (b"(403)" in denied.stderr or b"AccessDenied" in denied.stderr),
            "Expected production HEAD to be denied. No write performed.")
    with tempfile.TemporaryDirectory() as temp:
        source, dest = Path(temp)/"source.png", Path(temp)/"readback.png"
        source.write_bytes(data)
        put = aws("s3api", "put-object", *opts, "--key", key,
                  "--if-none-match", "*", "--body", str(source),
                  "--content-type", "image/png", "--checksum-sha256",
                  base64.b64encode(digest.digest()).decode())
        version = put.get("VersionId")
        require(version and version != "null", "No version ID returned")
        got = aws("s3api", "get-object", *opts, "--key", key,
                  "--version-id", version, str(dest))
        require(got.get("VersionId") == version and
                got.get("ServerSideEncryption") == "AES256" and
                dest.read_bytes() == data, "Version, encryption or byte comparison failed")
    return dict(status="verified", account=ACCOUNT, role=ROLE, region=REGION,
                bucket=BUCKET, key=key, version_id=version, source_commit=COMMIT,
                source_path=PATH, bytes=SIZE, sha256=SHA256,
                production_head_denied=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("repo", type=Path, nargs="?", default=Path("."))
    parser.add_argument("--profile", help="Optional attached worker profile only")
    args = parser.parse_args()
    print(json.dumps(verify(args.repo, args.profile), indent=2))
