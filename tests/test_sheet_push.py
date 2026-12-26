"""Replay real verification pushes offline, without checking out historical artwork."""
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.append(str(ROOT / "scripts"))
from verify_series_asset import CONTEXT
from validate_sheet_push import validate

REBA = "eaf8e172524c553f5537c8fa684b48d741bd4918"


class SheetPush(unittest.TestCase):
    def setUp(self):
        old = Path.cwd()
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        path = Path(tmp.name) / "candidate"
        subprocess.run(["git", "worktree", "add", "-q", "--detach", "--no-checkout",
                        str(path), REBA], cwd=ROOT, check=True)
        self.addCleanup(subprocess.run, ["git", "worktree", "remove", "--force", str(path)],
                        cwd=ROOT, check=True)
        os.chdir(path)
        self.addCleanup(os.chdir, old)

    def git(self, *args):
        return subprocess.check_output(["git", *args], text=True).strip()

    def event(self):
        return dict(CONTEXT, PUSH_BEFORE=self.git("rev-parse", "HEAD^"),
                    GITHUB_SHA=self.git("rev-parse", "HEAD"))

    def test_actual_key(self):
        self.assertIn("/reba-king-of-midian-key/", validate(self.event()))

    def test_third_packet_requires_exact_active_release(self):
        import json
        from unittest.mock import patch
        import validate_sheet_push as validator
        from test_review_backlog import window
        manifest = window()
        original = validator.git

        def snapshot(*args):
            if args[-1].endswith(":production/portraits/active-s3.json"):
                return json.dumps(manifest).encode()
            return original(*args)

        with patch.object(validator, "git", snapshot):
            self.assertIn("/reba-king-of-midian-key/", validate(self.event()))
            manifest["packets"][-1]["release_sha256"] = "0" * 64
            with self.assertRaises(ValueError):
                validate(self.event())
            manifest["packets"].pop()
            with self.assertRaises(ValueError):
                validate(self.event())

    def test_wrong_actor_retry_and_multiple_commits(self):
        for override in (dict(GITHUB_ACTOR="other"), dict(GITHUB_RUN_ATTEMPT="2"),
                         dict(PUSH_BEFORE=self.git("rev-parse", "HEAD^^"))):
            with self.assertRaises(ValueError):
                validate({**self.event(), **override})

    def test_portrait_is_not_a_sheet(self):
        self.git("update-ref", "HEAD", self.git("rev-parse", "650841990002779b10eb672fa2cb155dd2541224"))
        with self.assertRaises(ValueError):
            validate(self.event())

    def test_extra_change_or_wrong_digest(self):
        request = self.git("diff", "--name-only", "HEAD^", "HEAD")
        for extra in (True, False):
            self.git("update-ref", "HEAD", REBA)
            self.git("read-tree", REBA)
            path = Path("other.md" if extra else request)
            path.parent.mkdir(parents=True, exist_ok=True)
            data = self.git("show", REBA + ":" + request)
            path.write_text("extra" if extra else data.replace('"sha256": "', '"sha256": "0', 1))
            self.git("add", str(path))
            commit = self.git("-c", "user.name=Test", "-c", "user.email=test@example.org",
                              "commit-tree", self.git("write-tree"), "-p", REBA + "^", "-m", "test")
            self.git("update-ref", "HEAD", commit)
            with self.assertRaises(ValueError):
                validate(self.event())
