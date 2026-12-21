"""Disposable Git fixtures with text stand-ins. No production data or AWS."""
import hashlib
import os
from pathlib import Path
import subprocess
import tempfile
import unittest
from unittest.mock import patch

import ci_historical_fixture as fixture


class RehearsalTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.scratch = Path(temp.name).resolve()
        repo = self.scratch / "repo"
        repo.mkdir()
        self.addCleanup(os.chdir, Path.cwd())
        os.chdir(repo)
        fixture.git("init", "-q", "-b", "main")
        fixture.git("config", "user.email", "fixture@example.invalid")
        fixture.git("config", "user.name", "Test")
        self.name = "assets/example.fixture"
        self.payload = b"text-only fixture"
        Path("assets").mkdir()
        Path(self.name).write_bytes(self.payload)
        Path("README.md").write_text("original")
        self.source = self.commit()
        self.entries = fixture.tree(self.source)
        self.entry = dict(bytes=len(self.payload), sha256=hashlib.sha256(self.payload).hexdigest())

    def commit(self):
        fixture.git("add", "-A")
        fixture.git("commit", "-qm", "fixture")
        return fixture.git("rev-parse", "HEAD").decode().strip()

    def test_current_text_before_and_after_retirement(self):
        for retired in [False, True]:
            Path("README.md").write_text(f"current {retired}")
            if retired:
                Path(self.name).unlink()
                Path(fixture.MARKER).parent.mkdir()
                Path(fixture.MARKER).write_text("active")
            head = self.commit()
            present = fixture.check_inventory(fixture.tree(head), self.entries, {self.name})
            with fixture.clean_candidate(self.scratch, head, present) as root:
                self.assertFalse((root / self.name).exists())
                self.assertNotIn(self.name.encode(), fixture.git("ls-files", cwd=root))
                self.assertEqual((root / "README.md").read_text(), f"current {retired}")
                fixture.git("merge-base", "--is-ancestor", self.source, "HEAD", cwd=root)
                fixture.hydrate(root, self.entries, [(self.entry, [self.name])])
                self.assertEqual((root / self.name).read_bytes(), self.payload)
                self.assertNotIn(self.name.encode(), fixture.git("ls-files", cwd=root))
                clone = self.scratch / f"clone-{retired}"
                fixture.git("clone", "--quiet", "--shared", "--no-checkout", str(root), str(clone))
                fixture.git("cat-file", "-e", self.source, cwd=clone)
            self.assertFalse(root.exists())
            self.assertEqual(Path(self.name).exists(), not retired)
            self.assertEqual(fixture.git("status", "--porcelain"), b"")

    def test_rejects_drift_and_early_deletion(self):
        for candidate in [{}, {self.name: (b"100644", b"wrong")},
                          {**self.entries, "other.jpg": (b"100644", b"extra")}]:
            with self.assertRaises(ValueError):
                fixture.check_inventory(candidate, self.entries, {self.name})
        with self.assertRaises(ValueError):
            fixture.check_inventory({**self.entries, fixture.MARKER: (b"100644", b"text")},
                                    self.entries, {self.name, "missing"})

    def test_bad_hash_cleans_up_and_does_not_write(self):
        bad = dict(self.entry, sha256="0"*64)
        with self.assertRaises(ValueError):
            with fixture.clean_candidate(self.scratch, self.source, {self.name}) as root:
                fixture.hydrate(root, self.entries, [(bad, [self.name])])
        self.assertFalse(root.exists())
        self.assertEqual(Path(self.name).read_bytes(), self.payload)

    def test_cli_refuses_non_ci(self):
        with patch.dict(os.environ, {}, clear=True), patch.object(subprocess, "check_output") as git:
            with self.assertRaises(ValueError):
                fixture.main()
            git.assert_not_called()
