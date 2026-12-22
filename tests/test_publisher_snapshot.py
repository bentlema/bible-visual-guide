"""Offline publisher snapshot regressions. No AWS or GitHub calls."""
import hashlib
import importlib.util
from pathlib import Path
import tempfile
import unittest

path = Path(__file__).resolve().parents[1] / "scripts" / "publisher_snapshot.py"
spec = importlib.util.spec_from_file_location("publisher_snapshot", path)
snapshot = importlib.util.module_from_spec(spec)
spec.loader.exec_module(snapshot)


class SnapshotTest(unittest.TestCase):
    def test_preserve_original_timezone_and_message(self):
        person = dict(name="Example", email="a@example.org", date="1970-01-01T00:00:00Z")
        tree = "1" * 40
        parent = "2" * 40
        raw = (f"tree {tree}\nparent {parent}\nauthor Example <a@example.org> 0 -0800\n"
               "committer Example <a@example.org> 0 -0800\n\nTicket\n").encode()
        commit = dict(tree=dict(sha=tree), parents=[dict(sha=parent)], author=person,
                      committer=person, message="Ticket",
                      sha=hashlib.sha1(f"commit {len(raw)}\0".encode() + raw).hexdigest())
        self.assertEqual(snapshot.commit_bytes(commit), raw)
        with self.assertRaises(ValueError):
            snapshot.commit_bytes(dict(commit, message="Modified"))

    def test_reject_repeated_issuers_before_creating_destination(self):
        with tempfile.TemporaryDirectory() as tmp:
            dest = Path(tmp) / "private"
            with self.assertRaises(ValueError):
                snapshot.assemble(Path(tmp), dest, "1" * 40, ["2" * 40] * 8)
            self.assertFalse(dest.exists())

    def test_refuse_git_scratch(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / ".git").mkdir()
            with self.assertRaises(ValueError):
                snapshot.assemble(root, root / "dest", "a" * 40, [str(i) * 40 for i in range(8)])
