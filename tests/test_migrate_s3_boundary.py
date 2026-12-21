"""Temporary signature fixtures and a fake S3 API. Never invoke AWS."""
import base64
import contextlib
import io
import json
import os
from pathlib import Path
import struct
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import migrate_s3_boundary as m

COMMIT = "a"*40


class MigrationTests(unittest.TestCase):
    def mock(self, obj, name, **kw):
        p = patch.object(obj, name, **kw)
        self.addCleanup(p.stop)
        return p.start()

    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.out = Path(tmp.name)
        self.rows, self.blobs, self.store, self.puts = [], {}, {}, []
        self.markers, self.more, self.failure = [], [], None
        for n in range(18):
            suffix = "jpg" if n == 17 else "png"
            data = ((b"\xff\xd8\xff\xc0\0\x0b\x08\0\x03\0\x02"
                     if n == 17 else b"\x89PNG\r\n\x1a\n\0\0\0\rIHDR"+struct.pack(">II",2,3))
                    + str(n).encode())
            key = (f"people/individuals/person-{n}/adult/v001/original.png" if n < 8 else
                   f"people/comparison-keys/numbers/{m.boundary.SCOPE}/key-{n}/v001/original.{suffix}")
            self.blobs[key] = data
            self.rows.append(dict(key=key, path="source/"+key, bytes=len(data),
                                  sha256=m.sha(data), git_blob=key))
        self.inventory = dict(commit=COMMIT, images=self.rows, bytes=sum(map(len,self.blobs.values())))
        self.first = self.rows[0]["key"]
        self.mock(m, "tip", return_value=COMMIT)
        self.mock(m, "prior_versions", return_value={"old":"prior"})
        self.mock(m, "git", side_effect=lambda *a: self.blobs[a[-1]])
        self.api = self.mock(m, "aws", side_effect=self.aws)

    def aws(self, service, op, *args):
        def val(k):
            return args[args.index(k)+1]
        if service == "sts":
            return {"Account":m.ACCOUNT, "Arn":f"arn:aws:iam::{m.ACCOUNT}:user/bentlema"}
        self.assertEqual(val("--bucket"), m.BUCKET)
        self.assertEqual(val("--expected-bucket-owner"), m.ACCOUNT)
        if op == "get-bucket-versioning":
            return {"Status":"Enabled"}
        if op == "list-object-versions":
            self.assertNotIn("--no-paginate", args)
            if "--prefix" in args:
                prefix = val("--prefix")
                return dict(IsTruncated=False, Versions=[dict(Key=k,VersionId=v,IsLatest=True)
                            for k,v in self.store.items() if k.startswith(prefix)])
            return dict(DeleteMarkers=self.markers, Versions=self.more+[
                        dict(Key="old",VersionId="prior",IsLatest=True)]+[
                        dict(Key=k,VersionId=v,IsLatest=True) for k,v in self.store.items()])
        key = val("--key")
        data = self.blobs[key]
        checksum = base64.b64encode(bytes.fromhex(m.sha(data))).decode()
        mime = "image/jpeg" if key.endswith(".jpg") else "image/png"
        if op == "put-object":
            self.assertNotIn(key, self.store)
            self.assertEqual(val("--if-none-match"), "*")
            self.assertEqual(val("--checksum-sha256"), checksum)
            self.assertEqual(val("--server-side-encryption"), "AES256")
            self.assertEqual(val("--content-type"), mime)
            self.assertEqual(Path(val("--body")).read_bytes(), data)
            self.puts.append(key)
            self.store[key] = f"-opaque_{len(self.store)}"
            if self.failure == "uncertain":
                raise subprocess.TimeoutExpired("fixture", 1)
            return dict(VersionId=self.store[key], ServerSideEncryption="AES256", ChecksumSHA256=checksum)
        self.assertIn(op, ("head-object", "get-object"))
        self.assertEqual(val("--checksum-mode"), "ENABLED")
        info = dict(VersionId=self.store[key], ContentLength=len(data), ContentType=mime,
                    ServerSideEncryption="AES256", ChecksumSHA256=checksum)
        if op == "get-object":
            self.assertIn("--version-id="+self.store[key], args)
            Path(args[-1]).write_bytes(b"bad" if self.failure == "bytes" else data)
            if self.failure in info:
                info[self.failure] = "wrong"
        elif self.failure == "head":
            info["VersionId"] = "wrong"
        return info

    def run_copy(self, apply, name="report"):
        out = self.out/name
        out.mkdir()
        with contextlib.redirect_stdout(io.StringIO()):
            return m.transfer(self.inventory, out, apply)

    def test_complete_and_second_apply_reads_only(self):
        self.assertEqual(self.run_copy(True), 0)
        self.assertEqual(len(self.puts), 18)
        self.assertEqual(self.run_copy(True,"second"), 0)
        self.assertEqual(len(self.puts), 18)
        folder = self.out/"second"
        self.assertEqual(sorted(p.name for p in folder.iterdir()), ["complete.json","inventory.json","verified.jsonl"])
        stamp = json.loads((folder/"complete.json").read_text())
        report = (folder/"verified.jsonl").read_bytes()
        self.assertEqual(stamp["verified_sha256"], m.sha(report))
        self.assertEqual(len(report.splitlines()), 18)
        self.assertEqual(json.loads(report.splitlines()[-1])["media_type"], "image/jpeg")

    def test_uncertain_then_read_only_then_resume(self):
        self.failure = "uncertain"
        with self.assertRaises(subprocess.TimeoutExpired):
            self.run_copy(True)
        self.assertEqual(self.puts, [self.first])
        self.assertFalse((self.out/"report/complete.json").exists())
        self.failure = None
        self.assertEqual(self.run_copy(False,"reconcile"), 2)
        self.assertEqual(len(json.loads((self.out/"reconcile/missing.json").read_text())), 17)
        self.assertEqual(self.puts, [self.first])
        self.assertEqual(self.run_copy(True,"resume"), 0)
        self.assertEqual(len(set(self.puts)), len(self.puts))
        self.assertEqual(self.run_copy(False,"complete"), 0)

    def test_bad_existing_blocks_all_writes(self):
        self.store[self.rows[-1]["key"]] = "v1"
        for invalid in ("head","VersionId","ContentLength","ContentType","ServerSideEncryption","ChecksumSHA256","bytes"):
            self.failure = invalid
            with self.subTest(field=invalid), self.assertRaises(ValueError):
                self.run_copy(True,invalid)
            self.assertFalse(self.puts)

    def test_marker_or_unexpected_history_blocks_all_writes(self):
        self.markers = [{"Key": self.first}]
        with self.assertRaises(ValueError):
            self.run_copy(True,"marker")
        self.markers.clear()
        self.more = [dict(Key=self.first, VersionId="old", IsLatest=False)]
        with self.assertRaises(ValueError):
            self.run_copy(True,"history")
        self.more.clear()
        m.prior_versions.return_value = {"missing":"old"}
        with self.assertRaises(ValueError):
            self.run_copy(True,"baseline")
        self.assertFalse(self.puts)

    def test_cli_requires_clean_pinned_commit_and_identity(self):
        with patch.object(m.boundary,"main",return_value=2):
            self.assertEqual(m.main([]), 2)
        with patch.dict(os.environ, {}, clear=True):
            for flags in (["--apply"], ["--reconcile","--commit",COMMIT],
                          ["--apply","--profile","admin","--commit","f"*40]):
                with self.assertRaises(ValueError):
                    m.main(flags)
            with patch.dict(os.environ, {"AWS_SESSION_TOKEN":"fixture"}), self.assertRaises(ValueError):
                m.main(["--apply","--profile","admin","--commit",COMMIT])
        self.api.assert_not_called()
        self.api.side_effect = None
        self.api.return_value = {"Account":"wrong"}
        with self.assertRaises(ValueError): self.run_copy(True)
        self.assertEqual(self.api.call_count,1)

    def test_reject_incomplete_pagination(self):
        for partial in ({"IsTruncated": True}, {"NextToken": "more"}):
            with patch.object(m,"s3",return_value=partial), self.assertRaises(ValueError):
                m.versions({}, {self.first})
        self.assertFalse(self.puts)

    def test_no_cli_retries(self):
        with patch.object(m.subprocess, "run",return_value=subprocess.CompletedProcess([],1)) as run:
            with self.assertRaises(ValueError):
                self.original_aws("s3api","put-object")
            run.assert_called_once()
            argv = run.call_args.args[0]
            self.assertEqual(argv[argv.index("--profile")+1], "admin")
            self.assertEqual(run.call_args.kwargs["env"]["AWS_MAX_ATTEMPTS"], "1")

    original_aws = staticmethod(m.aws)


if __name__ == "__main__":
    unittest.main()
