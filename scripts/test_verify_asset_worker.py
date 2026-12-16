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
