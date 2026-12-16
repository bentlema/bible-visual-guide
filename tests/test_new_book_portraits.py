"""Exercise the full checkout's finite roster and verify durable transaction evidence."""
import hashlib
import json
import subprocess
import unittest
from pathlib import Path

from scripts import new_book_portraits as portraits


class NewBookTransactions(unittest.TestCase):
    def test_charge_and_saved_evidence(self):
        rows = portraits.roster()
        self.assertEqual(len(rows), 15)
        base = portraits.BASE
        charges = {p.stem: p for p in (base / "charges").glob("*.json")}
        receipts = {p.stem: p for p in (base / "receipts").glob("*.json")}
        self.assertLessEqual(charges.keys(), rows.keys())
        self.assertLessEqual(receipts.keys(), charges.keys())
        if charges:
            portraits.load_review()
        for person, path in charges.items():
            charge = json.loads(path.read_bytes())
            self.assertEqual({k: charge[k] for k in rows[person]}, rows[person])
            self.assertEqual(charge["prompt_sha256"], hashlib.sha256(charge["prompt"].encode()).hexdigest())
            self.assertEqual(charge["dispatch_id"], f"{portraits.SCOPE}-{person}-v1")
        originals = set()
        for person, path in receipts.items():
            receipt = json.loads(path.read_bytes())
            self.assertEqual(receipt["person_id"], person)
            self.assertEqual(receipt["dispatch_id"], json.loads(charges[person].read_bytes())["dispatch_id"])
            self.assertEqual(receipt["profile_version"], 1)
            self.assertEqual(receipt["owner_review"], "pending")
            commit = receipt["origin_url"].split("/")[-1]
            self.assertRegex(commit, r"^[0-9a-f]{40}$")
            introduced = subprocess.check_output(["git", "diff-tree", "--no-commit-id", "-r", "--diff-filter=A", "--name-only", commit, "--", str(charges[person])], text=True)
            self.assertEqual(introduced.strip(), str(charges[person]))
            self.assertEqual(subprocess.check_output(["git", "show", f"{commit}:{charges[person]}"]), charges[person].read_bytes())
            self.assertEqual(receipt["charge_sha256"], portraits.digest(charges[person].read_bytes()))
            pin = receipt["original"]
            original = Path(pin["path"])
            self.assertEqual(original.parent, base / "originals")
            self.assertEqual(original.stem, person)
            self.assertEqual(original.stat().st_size, pin["bytes"])
            self.assertEqual(portraits.digest(original.read_bytes()), pin["sha256"])
            self.assertNotIn(pin["sha256"], originals)
            originals.add(pin["sha256"])
        self.assertEqual({p.stem for p in (base / "originals").glob("*")}, receipts.keys())
