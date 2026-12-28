"""Exercise pure inheritance and conflicting packet histories in disposable Git."""
import os
from pathlib import Path
import sys
import tempfile
from types import SimpleNamespace
import unittest
from unittest.mock import patch

sys.path.append(str(Path(__file__).resolve().parents[1] / "scripts"))
import series_entry as entry

git = entry.git
PACKET = SimpleNamespace(BASE="production/portraits/packet", PEOPLE=("a", "b", "c", "d", "e", "f", "g", "h"))
PATHS = ("production/portraits/packet/charges", "production/portraits/packet/receipts")


class Inheritance(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.addCleanup(os.chdir, os.getcwd())
        os.chdir(temp.name)
        git("init", "-q")
        git("config", "user.name", "Test")
        git("config", "user.email", "test@example.org")
        self.base = self.change("initial.md")
        self.other = self.change("docs.md")
        git("checkout", "-q", "--detach", self.base)
        self.charge = self.change("production/portraits/packet/charges/a.json", "production/portraits/packet/charges/b.json")
        self.receipt = self.change("production/portraits/packet/receipts/a.json")
        self.second = self.change("production/portraits/packet/receipts/b.json")

    def change(self, *names, value="test"):
        for name in names:
            path = Path(name)
            path.parent.mkdir(exist_ok=True, parents=True)
            path.write_text(value)
        git("add", "-A")
        git("commit", "-qm", "test")
        return git("rev-parse", "HEAD")

    def merge(self, left, right, tree):
        rev = git("commit-tree", tree + "^{tree}", "-p", left, "-p", right, "-m", "merge")
        git("checkout", "-q", "--detach", rev)
        return rev

    def test_either_parent_can_advance_without_an_extra_charge(self):
        for a, b in ((self.other, self.second), (self.second, self.other)):
            head = self.merge(a, b, self.second)
            self.assertEqual(entry.history(head, PATHS), [self.charge, self.receipt, self.second])
            self.assertEqual(entry.state(PACKET)[:2], (2, 2))
            self.assertEqual(set(entry.state(PACKET)[2].values()), {self.charge})
            self.assertEqual(entry.history(head, ["production/portraits/packet/receipts/b.json"]), [self.second])
            self.change("production/portraits/packet/charges/c.json", "production/portraits/packet/charges/d.json")
            self.assertEqual(entry.state(PACKET)[:2], (4, 2))

    def test_merge_cannot_change_or_drop_receipts(self):
        changed = self.change("production/portraits/packet/receipts/b.json", value="other")
        for tree in (changed, self.other, self.receipt):
            head = self.merge(self.other, self.second, tree)
            with self.assertRaises(ValueError):
                entry.history(head, PATHS)

    def test_independent_identical_or_reverted_attempts_rejected(self):
        git("checkout", "-q", "--detach", self.other)
        duplicate = self.change("production/portraits/packet/charges/a.json", "production/portraits/packet/charges/b.json")
        git("rm", "-q", "-r", "--", "production/portraits/packet/charges")
        git("commit", "-qm", "remove")
        reverted = git("rev-parse", "HEAD")
        for branch in (duplicate, reverted):
            head = self.merge(branch, self.second, self.second)
            with self.assertRaises(ValueError):
                entry.history(head, PATHS)

    def test_nonmerge_mutation_reaches_original_validator(self):
        self.change("production/portraits/packet/charges/a.json", value="changed")
        with self.assertRaises(ValueError):
            entry.state(PACKET)

    def test_transparent_wrappers_restore_original_imports(self):
        old = entry.producer.state, entry.sheet.state
        for module, args in ((entry.producer, ["scope", "status"]), (entry.sheet, ["--scope", "scope", "build"]),
                             (entry.producer, ["validate", self.charge, self.receipt])):
            def run(*received):
                self.assertIs(entry.producer.state, entry.legacy_state)
                self.assertIs(entry.sheet.state, entry.legacy_state)
                if args[0] == "validate":
                    self.assertEqual(received, ("packet", *args))
            with patch.object(sys, "argv", ["series_entry.py", *args]), patch.object(module, "main", side_effect=run):
                entry.main()
            self.assertEqual(old, (entry.producer.state, entry.sheet.state))
