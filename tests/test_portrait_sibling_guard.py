import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from portrait_sibling_guard import LEDGER, verify_sibling_history


class SiblingHistoryTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.git("init", "-q")
        self.git("config", "user.name", "Fixture")
        self.git("config", "user.email", "fixture@example.invalid")
        self.target = {"state": "dispatched", "dispatch": "target"}
        self.rows = {"first": self.target.copy(), "historical": {"state": "spent"}}
        self.journal = {}
        self.base = self.commit()

    def git(self, *args):
        return subprocess.check_output(["git", "-C", str(self.root), *args]).decode().strip()

    def write(self, path, data):
        dest = self.root / path
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_bytes(data)
        return {"path": path, "bytes": len(data), "sha256": hashlib.sha256(data).hexdigest()}

    def commit(self):
        self.write(LEDGER, json.dumps({"assignments": self.rows}).encode())
        self.git("add", ".")
        self.git("commit", "-qm", "fixture")
        return self.git("rev-parse", "HEAD")

    def charge(self):
        row = {"assigned_from": self.base, "state": "dispatched", "attempt": "a" * 32}
        self.rows["second"] = row
        head = self.commit()
        self.journal[head] = ("second", dict(row))
        return head

    def check(self, head):
        return verify_sibling_history(self.root, self.base, head, "first", self.target, {"second"}, self.journal)

    def test_charge_and_save(self):
        charge = self.charge()
        self.assertEqual(self.check(charge), charge)
        receipt = "production/portraits/receipts/second-" + "a" * 32 + ".json"
        row = self.rows["second"]
        row.update(state="saved", original=self.write("production/portraits/originals/second.png", b"sample"),
                   receipt=self.write(receipt, b"{}"))
        head = self.commit()
        self.journal[head] = ("second", dict(row))
        self.assertEqual(self.check(head), head)
        self.journal[head][1]["original"]["sha256"] = "0" * 64
        with self.assertRaisesRegex(ValueError, "artifact differs"):
            self.check(head)

    def test_rejects_unexpected_path_in_charge(self):
        self.write("unrelated.txt", b"unauthorized")
        with self.assertRaisesRegex(ValueError, "changed paths"):
            self.check(self.charge())

    def test_rejects_mutation_restored_in_later_commit(self):
        self.rows["historical"]["state"] = "saved"
        self.charge()
        self.rows["historical"]["state"] = "spent"
        with self.assertRaisesRegex(ValueError, "ledger mutation"):
            self.check(self.commit())

    def test_rejects_unknown_commit(self):
        head = self.charge()
        self.journal.clear()
        with self.assertRaisesRegex(ValueError, "Unreviewed"):
            self.check(head)

    def test_rejects_target_mutation(self):
        self.rows["first"]["dispatch"] = "changed"
        with self.assertRaisesRegex(ValueError, "ledger mutation"):
            self.check(self.charge())

    def test_rejects_wrong_target_even_without_sibling(self):
        self.target["dispatch"] = "different"
        with self.assertRaisesRegex(ValueError, "Target charge mismatch"):
            self.check(self.base)

    def test_atomic_signed_publication(self):
        from portrait_qualification_publisher import publish, read_journal

        key = b"x" * 32
        self.git("update-ref", "refs/portrait-qualification/head", self.base)
        head = self.charge()
        publish(self.root, self.base, head, "second", self.rows["second"], key)
        self.journal = read_journal(self.root, [head], key)
        self.assertEqual(self.check(head), head)
        with self.assertRaisesRegex(ValueError, "authentication"):
            read_journal(self.root, [head], b"y" * 32)

        self.git("reset", "--soft", self.base)
        self.git("commit", "-qm", "losing sibling")
        loser = self.git("rev-parse", "HEAD")
        with self.assertRaises(subprocess.CalledProcessError):
            publish(self.root, self.base, loser, "second", self.rows["second"], key)
        self.assertEqual(self.git("rev-parse", "refs/portrait-qualification/head"), head)
        self.assertEqual(self.git("for-each-ref", "--format=%(refname)",
                                  "refs/portrait-qualification/journal/" + loser), "")


    def test_unrelated_file_cannot_be_published_or_signed(self):
        from portrait_qualification_publisher import publish
        self.git("update-ref", "refs/portrait-qualification/head", self.base)
        self.write("unrelated.txt", b"unauthorized")
        head = self.charge()
        with self.assertRaisesRegex(ValueError, "changed paths"):
            publish(self.root, self.base, head, "second", self.rows["second"], b"k" * 32)
        self.assertEqual(self.git("rev-parse", "refs/portrait-qualification/head"), self.base)
        self.assertEqual(self.git("for-each-ref", "refs/portrait-qualification/journal"), "")
