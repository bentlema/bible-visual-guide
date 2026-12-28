import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import validate_handoff as gate


def git(*args):
    return subprocess.check_output(["git", *args]).decode().strip()


class Handoff(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.addCleanup(os.chdir, os.getcwd())
        os.chdir(tmp.name)
        git("init", "-q")
        git("config", "user.name", "Fixture")
        git("config", "user.email", "fixture@example.invalid")
        self.path = Path(gate.PATH)
        self.path.parent.mkdir()
        self.marker = Path(gate.MARKER)
        self.marker.parent.mkdir()
        self.marker.write_text("active")
        self.old = "## Earlier\n\nKeep this text.\n"
        self.path.write_text(gate.TITLE + self.old)
        self.env = dict(PUSH_BEFORE=self.commit("base"), GITHUB_REF="refs/heads/main",
                        GITHUB_EVENT_NAME="push")
        self.path.write_text(gate.TITLE + "## Today\n\nVerified.\n\n" + self.old)

    def commit(self, subject="S3 handoff - fixture"):
        git("add", ".")
        git("commit", "-qm", subject)
        return git("rev-parse", "HEAD")

    def test_append(self):
        env = dict(self.env, GITHUB_SHA=self.commit())
        gate.validate(env)
        for change in [dict(GITHUB_REF="refs/heads/other"), dict(GITHUB_EVENT_NAME="pull_request"),
                       dict(PUSH_BEFORE="0"*40), dict(GITHUB_SHA=self.env["PUSH_BEFORE"])]:
            with self.assertRaises(ValueError):
                gate.validate({**env, **change})

    def test_extra_deletion(self):
        self.marker.unlink()
        with self.assertRaises(ValueError):
            gate.validate(dict(self.env, GITHUB_SHA=self.commit()))

    def test_mixed(self):
        Path("extra").write_text("hello")
        with self.assertRaises(ValueError):
            gate.validate(dict(self.env, GITHUB_SHA=self.commit()))

    def test_untrusted_subject(self):
        with self.assertRaises(ValueError):
            gate.validate(dict(self.env, GITHUB_SHA=self.commit("other")))

    def test_rewrite(self):
        self.path.write_text(self.path.read_text().replace("Keep", "Changed"))
        with self.assertRaises(ValueError):
            gate.validate(dict(self.env, GITHUB_SHA=self.commit()))

    def test_private_url(self):
        self.path.write_text(self.path.read_text().replace("Verified.", "X-Amz-Signature=value"))
        with self.assertRaises(ValueError):
            gate.validate(dict(self.env, GITHUB_SHA=self.commit()))
