import hashlib
import json
from pathlib import Path
import unittest
from unittest.mock import patch
import verify_asset_worker as worker

FIXTURE = b"fixture bytes"


class WorkerTest(unittest.TestCase):
    def test_round_trip(self):
        def cli(*args):
            if args[0] == "git":
                return FIXTURE
            if "get-caller-identity" in args:
                return json.dumps({"Account": worker.ACCOUNT,
                                   "Arn": f"arn:aws:sts::{worker.ACCOUNT}:assumed-role/{worker.ROLE}/test"}).encode()
            key = args[args.index("--key")+1]
            self.assertTrue(key.startswith("system/worker-tests/"))
            if "put-object" in args:
                self.assertEqual(args[args.index("--if-none-match")+1], "*")
                self.assertEqual(Path(args[args.index("--body")+1]).read_bytes(), FIXTURE)
                return b'{"VersionId":"test-version"}'
            self.assertIn("get-object", args)
            self.assertEqual(args[args.index("--version-id")+1], "test-version")
            Path(args[-1]).write_bytes(FIXTURE)
            return b'{"VersionId":"test-version","ServerSideEncryption":"AES256"}'
        with patch.object(worker, "command", cli), \
             patch.object(worker, "SIZE", len(FIXTURE)), \
             patch.object(worker, "SHA256", hashlib.sha256(FIXTURE).hexdigest()), \
             patch.object(worker.subprocess, "run") as denied:
            denied.return_value.returncode = 254
            denied.return_value.stderr = b"(403)"
            result = worker.verify(Path("."))
        self.assertTrue(result["production_head_denied"])
        self.assertEqual(result["version_id"], "test-version")
        self.assertEqual(result["bytes"], len(FIXTURE))

    def test_generated_asset_roundtrip_and_denials(self):
        from types import SimpleNamespace
        stored = {}
        negative_calls = []
        def cli(*args):
            self.assertEqual(args[0], "aws", "Fresh generation must not read an image from Git")
            if "get-caller-identity" in args:
                return json.dumps({"Account": worker.ACCOUNT,
                                   "Arn": f"arn:aws:sts::{worker.ACCOUNT}:assumed-role/{worker.ROLE}/test"}).encode()
            key = args[args.index("--key") + 1]
            self.assertTrue(key.startswith("system/worker-tests/"))
            self.assertTrue(key.endswith("/generated-chart.png"))
            if "put-object" in args:
                self.assertEqual(args[args.index("--if-none-match") + 1], "*")
                stored["bytes"] = Path(args[args.index("--body") + 1]).read_bytes()
                self.assertTrue(stored["bytes"].startswith(b"\x89PNG\r\n\x1a\n"))
                return b'{"VersionId":"test-version"}'
            if "head-object" in args:
                return b'{"VersionId":"test-version"}'
            self.assertIn("get-object", args)
            self.assertEqual(args[args.index("--version-id") + 1], "test-version")
            Path(args[-1]).write_bytes(stored["bytes"])
            return b'{"VersionId":"test-version","ServerSideEncryption":"AES256"}'

        def denied(args, **kwargs):
            negative_calls.append(args)
            if "head-object" in args:
                self.assertEqual(args[args.index("--key") + 1], worker.PRODUCTION_KEY)
                return SimpleNamespace(returncode=254, stderr=b"(403)")
            self.assertIn("put-object", args)
            self.assertIn("system/worker-tests/", args[args.index("--key")+1])
            data = Path(args[args.index("--body")+1]).read_bytes()
            if "--if-none-match" in args:
                self.assertEqual(data, stored["bytes"])
                return SimpleNamespace(returncode=254, stderr=b"(PreconditionFailed)")
            self.assertNotEqual(data, stored["bytes"])
            return SimpleNamespace(returncode=254, stderr=b"(AccessDenied)")

        with patch.object(worker, "command", cli), patch.object(worker.subprocess, "run", denied):
            result = worker.verify(Path("."), generate_fixture=True)
        self.assertEqual(len(negative_calls), 3)
        self.assertEqual(result["source"], "runner-generated")
        self.assertEqual(result["sha256"], hashlib.sha256(stored["bytes"]).hexdigest())
        self.assertTrue(result["duplicate_put_denied"])
        self.assertTrue(result["unconditional_put_denied"])
        self.assertTrue(result["latest_version_unchanged"])

    def test_fresh_asset_is_unique_and_valid_png(self):
        import struct
        a = worker.generated_png("first")
        b = worker.generated_png("second")
        self.assertNotEqual(a, b)
        self.assertEqual(a[:8], b"\x89PNG\r\n\x1a\n")
        self.assertEqual(struct.unpack(">2I", a[16:24]), (320, 192))
        self.assertEqual(worker.generated_png("first"), a)

    def test_verify_staged_read_only(self):
        data = worker.generated_png("chat")
        key = "system/worker-tests/chat-intake/aaaaaaaa-aaaa-aaaa-aaaa-aaaaaaaaaaaa/image.png"
        calls = []
        def cli(*args):
            calls.append(args)
            self.assertEqual(args[0], "aws")
            if "get-caller-identity" in args:
                return json.dumps({"Account": worker.ACCOUNT,
                                   "Arn": f"arn:aws:sts::{worker.ACCOUNT}:assumed-role/{worker.ROLE}/test"}).encode()
            self.assertIn("get-object", args)
            self.assertEqual(args[args.index("--key")+1], key)
            self.assertEqual(args[args.index("--version-id")+1], "v1")
            Path(args[-1]).write_bytes(data)
            return b'{"VersionId":"v1","ServerSideEncryption":"AES256"}'
        with patch.object(worker, "command", cli), patch.object(worker.subprocess, "run") as denied:
            denied.return_value.returncode = 254
            denied.return_value.stderr = b"(403)"
            result = worker.verify_staged(key, "v1", hashlib.sha256(data).hexdigest(), len(data))
        self.assertEqual(len(calls), 2)
        self.assertEqual(result["source"], "chat-intake")
        self.assertEqual(result["version_id"], "v1")

    def test_invalid_staged_key_rejected_before_aws(self):
        with patch.object(worker, "command") as command:
            with self.assertRaises(SystemExit):
                worker.verify_staged("people/unsafe.png", "v1", "a"*64, 5)
            command.assert_not_called()

    def test_wrong_identity_stops_before_git_or_s3(self):
        with patch.object(worker, "command", return_value=json.dumps(
            {"Account": worker.ACCOUNT,
             "Arn": f"arn:aws:iam::{worker.ACCOUNT}:user/admin"}).encode()) as cli:
            with self.assertRaises(SystemExit):
                worker.verify(Path("."))
        self.assertEqual(cli.call_count, 1)

    def test_no_write_if_production_access_allowed(self):
        def cli(*args):
            if args[0] == "git":
                return FIXTURE
            self.assertIn("get-caller-identity", args)
            return json.dumps({"Account": worker.ACCOUNT,
                               "Arn": f"arn:aws:sts::{worker.ACCOUNT}:assumed-role/{worker.ROLE}/test"}).encode()
        with patch.object(worker, "command", cli), \
             patch.object(worker, "SIZE", len(FIXTURE)), \
             patch.object(worker, "SHA256", hashlib.sha256(FIXTURE).hexdigest()), \
             patch.object(worker.subprocess, "run") as denied:
            denied.return_value.returncode = 0
            with self.assertRaises(SystemExit):
                worker.verify(Path("."))


if __name__ == "__main__":
    unittest.main()
