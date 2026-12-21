"""Offline checks for the owner-limited first production request. No AWS or generation."""
from pathlib import Path
import os
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import s3_numbers_packet as s


class QualificationTests(unittest.TestCase):
    def test_sheth_admission_before_charge(self):
        scope = s.QUALIFICATION
        _, _, base = s.legacy.scope_paths(scope)
        rows = s.qualification(scope)
        first = s.ROSTER[0]
        if (base / "charges" / (first + ".json")).exists():
            with self.assertRaises(ValueError):
                s.admit(scope, rows, base, first)
            return
        entry = s.admit(scope, rows, base, first)
        self.assertEqual(entry, s.storage(scope, first, "adult", 1))

    def test_legacy_producer_cannot_use_the_single_release(self):
        with self.assertRaises(ValueError):
            s.legacy.roster(s.QUALIFICATION)
        rows = s.qualification(s.QUALIFICATION)
        s.check_release(s.QUALIFICATION, rows, s.ROSTER[0])
        for name in s.ROSTER[1:]:
            with self.assertRaises(ValueError):
                s.check_release(s.QUALIFICATION, rows, name)
        with self.assertRaises(ValueError):
            s.qualification("20261220-numbers-sihon-agag")

    def test_fail_closed_on_unlimited_or_reordered_scope(self):
        auth, _, _ = s.legacy.scope_paths(s.QUALIFICATION)
        read = s.legacy.read
        for changes in ({"max_calls": 8}, {"max_calls": True}, {"owner_override": ""},
                        {"per_person": True}, {"per_person": 2}):
            data = dict(read(auth), **changes)
            with patch.object(s.legacy, "read", side_effect=lambda p: data if p == auth else read(p)):
                with self.assertRaises(ValueError):
                    s.qualification(s.QUALIFICATION)
        with patch.object(s.legacy, "roster", return_value=dict.fromkeys(reversed(s.ROSTER))):
            with self.assertRaises(ValueError):
                s.qualification(s.QUALIFICATION)

    def test_historical_evidence_without_originals(self):
        read = Path.read_bytes
        def metadata_only(path):
            self.assertNotIn("originals", path.parts)
            return read(path)
        with patch.object(Path, "read_bytes", metadata_only):
            s.check_archived_recovery()
        with patch.dict(s.RECOVERY_SHARDS, {"people-001.json": "0"*64}):
            with self.assertRaises(ValueError):
                s.check_archived_recovery()
        read_json = s.legacy.read
        def tampered(path):
            doc = read_json(path)
            if "replacements" in path.parts and "receipts" in path.parts:
                doc["original"]["sha256"] = "0"*64
            return doc
        with patch.object(s.legacy, "read", tampered):
            with self.assertRaises(ValueError):
                s.check_archived_recovery()

    def test_deleted_charge_cannot_reopen_release(self):
        with tempfile.TemporaryDirectory() as temp, patch.object(s, "admit", return_value={}):
            old = Path.cwd()
            try:
                os.chdir(temp)
                def git(*args):
                    subprocess.check_call(["git", *args])
                git("init", "-q")
                git("config", "user.name", "Test")
                git("config", "user.email", "test@example.invalid")
                base = Path("production/portraits")/s.QUALIFICATION
                charge = base/"charges"/(s.ROSTER[0]+".json")
                charge.parent.mkdir(parents=True)
                charge.write_text("{}")
                git("add", ".")
                git("commit", "-qm", "spent")
                charge.unlink()
                git("commit", "-qam", "removed")
                with self.assertRaisesRegex(ValueError, "already attempted"):
                    s.charge(s.QUALIFICATION, {}, base, s.ROSTER[0])
                self.assertFalse(charge.exists())
            finally:
                os.chdir(old)
