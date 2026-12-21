"""Verify one private asset upload using an attached short-lived worker identity."""
import argparse
import base64
import hashlib
import json
from pathlib import Path
import subprocess
import struct
import zlib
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


def generated_png(token):
    """Produce a small unique RGB test chart in memory; no image API or Git asset."""
    seed = hashlib.sha256(token.encode("utf-8")).digest()
    width, height = 320, 192
    rows = bytearray()
    for y in range(height):
        rows.append(0)  # PNG filter: None
        for x in range(width):
            band = min(7, x * 8 // width)
            height_px = 24 + seed[band] % 128
            if y >= height - 16 - height_px and y < height - 16 and 8 < x % 40 < 32:
                rows.extend((55 + seed[band + 8] % 180, 55 + seed[band + 16] % 180,
                             55 + seed[band + 24] % 180))
            else:
                rows.extend((244, 240, 232))
    def chunk(kind, data):
        return (struct.pack(">I", len(data)) + kind + data
                + struct.pack(">I", zlib.crc32(kind + data) & 0xffffffff))
    return (b"\x89PNG\r\n\x1a\n"
            + chunk(b"IHDR", struct.pack(">2I5B", width, height, 8, 2, 0, 0, 0))
            + chunk(b"tEXt", b"Run\x00" + token.encode("ascii"))
            + chunk(b"IDAT", zlib.compress(rows, 9)) + chunk(b"IEND", b""))


def verify(repo, profile=None, generate_fixture=False):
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
    run_id = str(uuid.uuid4())
    if generate_fixture:
        data = generated_png(run_id)
        source_info = dict(source="runner-generated", generated_id=run_id)
        name = "generated-chart.png"
    else:
        data = command("git", "-C", str(repo), "show", f"{COMMIT}:{PATH}")
        require(len(data) == SIZE and hashlib.sha256(data).hexdigest() == SHA256,
                "Incorrect input fixture")
        source_info = dict(source="pinned-git-fixture", source_commit=COMMIT, source_path=PATH)
        name = "isaac.png"
    digest = hashlib.sha256(data)
    key = f"system/worker-tests/{run_id}/{name}"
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
        if generate_fixture:
            # Repeat conditional creation, then try an unconditional replacement
            # on this disposable test key only. Never target production.
            duplicate = subprocess.run(aws_args("s3api", "put-object", *opts,
                "--key", key, "--if-none-match", "*", "--body", str(source),
                "--content-type", "image/png"), capture_output=True)
            require(duplicate.returncode != 0 and
                    (b"PreconditionFailed" in duplicate.stderr or b"(412)" in duplicate.stderr),
                    "Expected duplicate conditional PUT to fail with HTTP 412")
            replacement = Path(temp)/"replacement.png"
            replacement.write_bytes(generated_png(str(uuid.uuid4())))
            denied_replace = subprocess.run(aws_args("s3api", "put-object", *opts,
                "--key", key, "--body", str(replacement),
                "--content-type", "image/png"), capture_output=True)
            require(denied_replace.returncode != 0 and
                    (b"AccessDenied" in denied_replace.stderr or b"(403)" in denied_replace.stderr),
                    "Expected unconditional replacement to be forbidden")
            latest = aws("s3api", "head-object", *opts, "--key", key)
            require(latest.get("VersionId") == version, "Latest version unexpectedly changed")
        got = aws("s3api", "get-object", *opts, "--key", key,
                  "--version-id", version, str(dest))
        require(got.get("VersionId") == version and
                got.get("ServerSideEncryption") == "AES256" and
                dest.read_bytes() == data, "Version, encryption or byte comparison failed")
    return dict(status="verified", account=ACCOUNT, role=ROLE, region=REGION,
                bucket=BUCKET, key=key, version_id=version, **source_info,
                bytes=len(data), sha256=digest.hexdigest(), production_head_denied=True,
                **(dict(duplicate_put_denied=True, unconditional_put_denied=True,
                        latest_version_unchanged=True) if generate_fixture else {}))


def verify_staged(key, version, expected_sha256, expected_size, profile=None):
    """Read a staged upload using OIDC, without writing a new object."""
    import re
    require(re.fullmatch(r"system/worker-tests/chat-intake/[0-9a-f-]{36}/image\.png", key),
            "Expected a unique chat-intake test key")
    require(version and version != "null", "Exact version required")
    require(re.fullmatch(r"[0-9a-f]{64}", expected_sha256), "Expected SHA-256 required")
    require(0 < expected_size <= 20 * 1024 * 1024, "Invalid expected size")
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
            "Expected the dedicated worker identity")
    opts = ["--bucket", BUCKET, "--expected-bucket-owner", ACCOUNT]
    denied = subprocess.run(aws_args("s3api", "head-object", *opts,
                                    "--key", PRODUCTION_KEY), capture_output=True)
    require(denied.returncode != 0 and
            (b"(403)" in denied.stderr or b"AccessDenied" in denied.stderr),
            "Expected production HEAD to be denied")
    with tempfile.TemporaryDirectory() as temp:
        target = Path(temp)/"readback.png"
        got = aws("s3api", "get-object", *opts, "--key", key, "--version-id", version, str(target))
        data = target.read_bytes()
        require(got.get("VersionId") == version and
                got.get("ServerSideEncryption") == "AES256" and
                len(data) == expected_size and
                hashlib.sha256(data).hexdigest() == expected_sha256 and
                data.startswith(b"\x89PNG\r\n\x1a\n"),
                "Version, encryption, size, checksum or PNG signature mismatch")
    return dict(status="verified", source="chat-intake", account=ACCOUNT, role=ROLE,
                region=REGION, bucket=BUCKET, key=key, version_id=version,
                bytes=expected_size, sha256=expected_sha256, production_head_denied=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("repo", type=Path, nargs="?", default=Path("."))
    parser.add_argument("--profile", help="Optional attached worker profile only")
    parser.add_argument("--generate-fixture", action="store_true",
                        help="Create a fresh synthetic PNG, without reading artwork from Git")
    parser.add_argument("--staged-key", help="Existing off-Git chat-intake test key")
    parser.add_argument("--staged-version")
    parser.add_argument("--expected-sha256")
    parser.add_argument("--expected-size", type=int)
    args = parser.parse_args()
    if args.staged_key:
        require(not args.generate_fixture, "Choose one verification mode")
        require(args.staged_version and args.expected_sha256 and args.expected_size,
                "Staged key requires exact version, SHA-256 and size")
        result = verify_staged(args.staged_key, args.staged_version, args.expected_sha256,
                               args.expected_size, args.profile)
    else:
        require(not (args.staged_version or args.expected_sha256 or args.expected_size),
                "Staged verification arguments require a staged key")
        result = verify(args.repo, args.profile, args.generate_fixture)
    print(json.dumps(result, indent=2))
