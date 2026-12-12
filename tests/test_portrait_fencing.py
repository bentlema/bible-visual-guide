"""Safety tests for the non-activating v2 state transition prototype."""
import copy
import importlib.util
from pathlib import Path
import unittest

spec = importlib.util.spec_from_file_location("portrait_fencing", Path(__file__).resolve().parents[1] / "scripts/portrait_fencing.py")
f = importlib.util.module_from_spec(spec)
spec.loader.exec_module(f)


class FenceTests(unittest.TestCase):
    def setUp(self):
        self.legacy = {"schema_version": 1, "assignments": {
            "tubalcain": {"worker": "000004", "state": "dispatched", "dispatch": "old"},
            "lamech": {"worker": "000005", "state": "saved"},
            "isaac": {"worker": "000005", "state": "spent-no-original"}},
            "retired_zero_call_assignments": {"sarah": {"id": "historic"}}}
        self.manifest = {"total": 5, "entries": [{"person_id": p} for p in
                         ("tubalcain", "lamech", "isaac", "naamah", "reuben")]}
        self.s = f.migrate(self.legacy, self.manifest)
        self.a, self.b = f.new_token(), f.new_token()

    def claim(self, state=None, token=None, occurrence="run", limit=3):
        s = self.s if state is None else state
        return f.claim(s, s["revision"], "000005", occurrence, token or self.a,
                       limit=limit, now=10, ttl=10)

    def step(self, s, person, action, token=None, **kw):
        return f.advance(s, s["revision"], person, token or self.a, action, now=11, **kw)

    def test_migration_preserves_all_evidence_and_is_disabled(self):
        self.assertEqual(self.s["legacy"], self.legacy)
        self.assertFalse(self.s["activation"])
        self.assertEqual(self.s["jobs"], {})

    def test_duplicate_cannot_take_over_any_stage(self):
        s, p = self.claim()
        self.assertEqual(p, "naamah")
        for action, kw in (("reserve", {}), ("authorize", {"dispatch": "new"}),
                           ("consume", {"dispatch": "new"}), ("record", {"dispatch": "new", "receipt": "a"*64})):
            with self.assertRaises(f.FenceError):
                self.step(s, p, action, token=self.b, **kw)
            s = self.step(s, p, action, **kw)
        self.assertEqual(s["jobs"][p]["state"], "saved")
        with self.assertRaises(f.FenceError):
            self.step(s, p, "consume", dispatch="new")
        self.assertEqual(s["legacy"], self.legacy)

    def test_stale_revision_and_duplicate_occurrence(self):
        s, p = self.claim()
        with self.assertRaises(f.FenceError):
            f.advance(s, 0, p, self.a, "reserve", now=11)
        with self.assertRaises(f.FenceError):
            self.claim(s, token=self.b)

    def test_capacity_and_legacy_hold(self):
        with self.assertRaises(f.FenceError):
            self.claim(limit=1)
        with self.assertRaises(f.FenceError):
            f.claim(self.s, 0, "000004", "run", self.a, limit=3, now=10, ttl=10)

    def test_quarantine_preserves_charge_and_allows_unrelated_job(self):
        s, p = self.claim()
        s = self.step(s, p, "reserve")
        s = self.step(s, p, "authorize", dispatch="new")
        s = self.step(s, p, "consume", dispatch="new")
        s = f.quarantine(s, s["revision"], p, now=20)
        with self.assertRaises(f.FenceError):
            self.claim(s, token=self.b, occurrence="run2", limit=2)
        s, next_person = self.claim(s, token=self.b, occurrence="run2", limit=3)
        self.assertEqual(next_person, "reuben")
        with self.assertRaises(f.FenceError):
            self.step(s, p, "record", token=self.b, dispatch="new", receipt="b"*64)
        s = f.advance(s, s["revision"], p, self.a, "record", now=30, dispatch="new", receipt="a"*64)
        self.assertEqual(s["jobs"][p]["state"], "saved")
        self.assertEqual(s["legacy"], self.legacy)

    def test_unconsumed_quarantine_cannot_record(self):
        s, p = self.claim()
        s = self.step(s, p, "reserve")
        s = self.step(s, p, "authorize", dispatch="new")
        s = f.quarantine(s, s["revision"], p, now=20)
        with self.assertRaises(f.FenceError):
            f.advance(s, s["revision"], p, self.a, "record", now=30, dispatch="new", receipt="a"*64)
