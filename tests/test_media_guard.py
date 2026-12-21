import importlib.util
import os
from pathlib import Path
import subprocess
import tempfile
import unittest

module_path = Path(__file__).resolve().parents[1] / "scripts/media_guard.py"
spec = importlib.util.spec_from_file_location("media_guard", module_path)
guard = importlib.util.module_from_spec(spec)
spec.loader.exec_module(guard)


class GuardTest(unittest.TestCase):
    def setUp(self):
        self.cwd = Path.cwd()
        self.temp = tempfile.TemporaryDirectory()
        os.chdir(self.temp.name)
        self.git("init", "-q", "-b", "main")
        self.git("config", "user.email", "test@example.invalid")
        self.git("config", "user.name", "Test Fixture")
        Path("legacy.png").write_text("historical dummy fixture")
        Path("source.md").write_text("Initial")
        self.base = self.commit("historical")

    def tearDown(self):
        os.chdir(self.cwd)
        self.temp.cleanup()

    def git(self, *args):
        return subprocess.check_output(["git", *args]).decode().strip()

    def commit(self, msg):
        self.git("add", "-A")
        self.git("commit", "-qm", msg)
        return self.git("rev-parse", "HEAD")

    def test_metadata_and_unchanged_historical_media(self):
        Path("receipt.json").write_text('{"sha256":"digest"}')
        after = self.commit("receipt")
        self.assertEqual(guard.audit(self.base, after), [])

    def test_new_modified_renamed_media(self):
        Path("new.SVG").write_text("dummy fixture")
        Path("legacy.png").write_text("changed dummy")
        Path("new").write_text("another dummy")
        after = self.commit("media")
        self.assertEqual({p for _, p, _ in guard.audit(self.base, after)},
                         {"new.SVG", "legacy.png"})

    def test_add_then_remove(self):
        Path("bad.jpg").write_text("dummy fixture")
        self.commit("add")
        Path("bad.jpg").unlink()
        self.assertTrue(guard.audit(self.base, self.commit("remove")))

    def test_unrecognized_binary_lfs_inline(self):
        Path("binary.txt").write_bytes(b"dummy\x00")
        Path("pointer.txt").write_bytes(guard.LFS + b"\n")
        Path("inline.html").write_text('<img src="data:' + 'image/png;base64,fixture">')
        self.assertEqual(len(guard.audit(self.base, self.commit("hidden"))), 3)

    def test_marker_not_active_then_permanent(self):
        Path("draft.svg").write_text("dummy")
        pre = self.commit("legacy media")
        self.assertEqual(guard.audit(self.base, pre, True), [])
        marker = Path(guard.MARKER)
        marker.parent.mkdir()
        marker.write_text("active\n")
        active = self.commit("activate")
        self.assertEqual(guard.audit(pre, active, True), [])
        marker.unlink()
        with self.assertRaisesRegex(ValueError, "marker removed"):
            guard.audit(active, self.commit("remove marker"), True)

    def test_index_before_commit(self):
        Path("bad.webp").write_text("dummy")
        self.git("add", "bad.webp")
        self.assertEqual(guard.inspect(guard.changes("--cached", "HEAD")),
                         [("bad.webp", "media/archive extension")])

    def test_branch_merge_cannot_hide_added_media(self):
        self.git("checkout", "-qb", "topic")
        Path("bad.png").write_text("dummy")
        self.commit("add on branch")
        Path("bad.png").unlink()
        self.commit("remove on branch")
        self.git("checkout", "-q", "main")
        self.git("merge", "--no-ff", "-qm", "merge", "topic")
        self.assertTrue(guard.audit(self.base, self.git("rev-parse", "HEAD")))

    def test_transient_marker(self):
        marker = Path(guard.MARKER)
        marker.parent.mkdir()
        marker.write_text("active")
        active = self.commit("activate")
        marker.unlink()
        removed = self.commit("remove")
        with self.assertRaises(ValueError):
            guard.audit(self.base, removed, True)
        with self.assertRaises(ValueError):
            guard.audit(self.base, removed)
        marker.write_text("active")
        with self.assertRaises(ValueError):
            guard.audit(active, self.commit("replace"), True)

    def test_inline_before_git(self):
        entry = dict(path="production/portraits/scope/receipts/sample.json", mode="100644",
                     type="blob", content='{"original":{"key":"people/example.png"}}')
        def check(*entries):
            return guard.check_proposal(guard.json.dumps(entries).encode())
        from unittest.mock import patch
        with patch.object(guard, "git", side_effect=AssertionError):
            self.assertEqual(check(entry), [entry])
            for change in (dict(path="image.png"), dict(path="../file.json"), dict(mode="120000"),
                           dict(path=".github/workflows/test.md"), dict(sha="f"*40), dict(content=None),
                           dict(content='{"a":1,"a":2}'), dict(content='{"a":NaN}'),
                           dict(content=guard.json.dumps({"x": "A"*820})),
                           dict(content=guard.json.dumps({"x": "X-Amz-"+"Signature=example"})),
                           dict(content=r'{"x":"data\u003aimage/png;base64,sample"}')):
                with self.subTest(field=next(iter(change))), self.assertRaises(ValueError):
                    check(dict(entry, **change))
            with self.assertRaises(ValueError):
                check(entry, entry)


if __name__ == "__main__":
    unittest.main()
