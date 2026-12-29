"""Offline capacity decisions and fenced writes in a disposable portrait repository."""
from copy import deepcopy
from datetime import datetime, timedelta, timezone
import json
from pathlib import Path
import sys
import unittest
from unittest.mock import patch
import uuid

import test_portrait_four as fixture
import test_run_lock as locks

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import native_capacity as capacity


def evidence(now, guide="a"*40):
    return dict(observed_at=now.isoformat(), run_id=str(uuid.uuid4()), guide=guide,
                native_tool="image_gen__imagegen", service="no_restriction_observed",
                provider_remaining="unreported", daily="none_reported", other=[],
                reconciled=True, charged=0, outstanding=0)


class Capacity(unittest.TestCase):
    def setUp(self):
        self.now = datetime.now(timezone.utc)
        self.data = evidence(self.now)

    def decide(self, width=2, **changes):
        return capacity.decide(dict(self.data, **changes), width, self.now)

    def test_unreported_is_distinct_from_zero_and_never_a_balance(self):
        self.assertEqual(self.decide(), dict(provider_remaining="unreported", reservation_calls=2, charged=0))
        self.assertEqual(self.decide(4)["reservation_calls"], 4)
        self.assertEqual(self.decide(provider_remaining=15)["reservation_calls"], 2)
        for left in (0, 1, -1, False, 1.5, "2", "unknown", None):
            with self.subTest(left=left), self.assertRaises(ValueError):
                self.decide(provider_remaining=left)
        self.assertEqual(self.decide(provider_remaining=2)["provider_remaining"], 2)
        with self.assertRaises(ValueError):
            self.decide(4, provider_remaining=3)

    def test_lower_ceilings_apply_independently(self):
        caps = [dict(remaining=5), dict(limit=8, used=6)]
        self.decide(other=caps, daily=dict(remaining=2))
        with self.assertRaises(ValueError):
            self.decide(4, other=caps)
        for cap in [dict(remaining=1), dict(limit=10, used=9), dict(limit=2, used=3),
                    dict(limit=9), dict(limit=2, used=None), dict(limit=2, used=False),
                    dict(limit=4, used=-1), dict(limit=2, used=1, remaining=4), None, "unknown"]:
            for changes in [dict(daily=cap), dict(other=[dict(remaining=10), cap])]:
                with self.subTest(changes=changes), self.assertRaises(ValueError):
                    self.decide(provider_remaining=100, **changes)

    def test_width_and_aggregate_ceiling(self):
        for width in (2, 4):
            self.decide(width, charged=24-width)
            for used in (25-width, 24, 25, -1, True, 1.0):
                with self.subTest(width=width, used=used), self.assertRaises(ValueError):
                    self.decide(width, charged=used)
        for width in (0, 1, 3, 5, 8, 2.0, False):
            with self.subTest(width=width), self.assertRaises(ValueError):
                self.decide(width)

    def test_explicit_current_evidence_required(self):
        for field in self.data:
            missing = self.data.copy()
            del missing[field]
            with self.subTest(field=field), self.assertRaises(ValueError):
                capacity.decide(missing, 2, self.now)
        self.decide(observed_at=(self.now-timedelta(minutes=1)).isoformat())
        for changed in [dict(service="rate_limited"), dict(service="unknown"), dict(native_tool=None),
                        dict(native_tool="api"), dict(outstanding=1), dict(outstanding=False),
                        dict(reconciled=False), dict(reconciled=1), dict(other={}), dict(allow=True),
                        dict(guide="not-a-head"), dict(run_id="not-a-run"),
                        dict(observed_at=(self.now-timedelta(seconds=61)).isoformat()),
                        dict(observed_at=(self.now+timedelta(seconds=1)).isoformat())]:
            with self.subTest(changed=changed), self.assertRaises(ValueError):
                self.decide(**changed)


def pair_lock(now, observed, age=60):
    """Exercise the real acquire, begin and check policies with synthetic scheduler evidence."""
    start = now - timedelta(seconds=age)
    row = dict(id=observed["run_id"], started_at=start.isoformat(), completed_at=None,
               scheduled_for=(start+timedelta(minutes=20)).isoformat(), recorded_status="in_progress")
    bundle = dict(commit=dict(sha="a"*40, tree=dict(sha=locks.TREE), parents=[dict(sha="b"*40)],
                              message="000003 release " + str(uuid.uuid4())),
                  task=dict(id=locks.TASK, is_enabled=True, run_details=dict(run_history=dict(runs=[row]))),
                  run_id=row["id"], token=str(uuid.uuid4()), guide=observed["guide"], publisher="d"*40,
                  now=(start+timedelta(seconds=5)).isoformat(), phase="preflight", transaction="none")
    bundle["commit"] = locks.snapshot(bundle, "acquire")
    bundle.update(owned_sha=bundle["commit"]["sha"], phase="pair", transaction="test-pair",
                  now=(now-timedelta(seconds=2)).isoformat())
    bundle["commit"] = locks.snapshot(bundle, "begin")
    bundle["owned_sha"] = bundle["commit"]["sha"]
    return bundle


class FencedWave(unittest.TestCase):
    def setUp(self):
        self.case = fixture.Wave()
        self.addCleanup(self.case.doCleanups)
        self.case.setUp()
        self.now = datetime.now(timezone.utc)
        self.ev = evidence(self.now, self.case.base)
        self.lock = pair_lock(self.now, self.ev)
        self.doc = dict(evidence=self.ev, lock=self.lock)

    def charge(self, document, people=fixture.PEOPLE[:2], remaining=969, estimate=789):
        return capacity.prepare(fixture.SCOPE, "charge", people, remaining, estimate, document)

    def reject(self, doc, **kwargs):
        with self.assertRaises((KeyError, ValueError)):
            self.charge(doc, **kwargs)
        self.assertEqual(fixture.four.git("status", "--porcelain", "--untracked-files=all"), "")

    def test_admission_is_read_only_charge_requires_fresh_capability(self):
        dry = capacity.prepare(fixture.SCOPE, "admit", fixture.PEOPLE[:2], 969, 789, dict(evidence=self.ev))
        self.assertTrue(all(not Path(p).exists() for p in dry["paths"]))
        self.reject(dict(evidence=self.ev))
        for change in (dict(outstanding=1), dict(reconciled=False), dict(provider_remaining=1),
                       dict(guide="f"*40), dict(run_id=str(uuid.uuid4())), dict(service="quota_exhausted"),
                       dict(observed_at=(self.now-timedelta(seconds=4)).isoformat())):
            self.reject(dict(evidence=dict(self.ev, **change), lock=self.lock))
        result = self.charge(self.doc)
        self.assertEqual(result["paths"], dry["paths"])
        self.assertEqual(result["reservation_calls"], 2)
        records = [json.loads(Path(p).read_bytes()) for p in result["paths"]]
        self.assertEqual([r["person_id"] for r in records], list(fixture.PEOPLE[:2]))
        self.assertEqual(records[0]["charged_at"], records[1]["charged_at"])
        with self.assertRaises(ValueError):
            self.charge(self.doc)

    def test_account_for_other_rosters_before_charge(self):
        with patch.object(capacity, "recorded_since", return_value=2):
            with self.assertRaisesRegex(ValueError, "Reconcile all charges"):
                self.charge(dict(evidence=dict(self.ev, charged=1), lock=self.lock))
        self.assertEqual(fixture.four.git("status", "--porcelain", "--untracked-files=all"), "")
        with patch.object(capacity, "recorded_since", return_value=0):
            self.assertEqual(self.charge(self.doc)["reservation_calls"], 2)
        self.assertEqual(capacity.recorded_since(self.now-timedelta(minutes=1)), 2)

    def test_changed_lock_or_overlap_fails_before_writes(self):
        for change in (dict(token=str(uuid.uuid4())), dict(phase="metadata"), dict(transaction="wrong"),
                       dict(publisher="e"*40), dict(guide="f"*40), dict(owned_sha="9"*40)):
            self.reject(dict(evidence=self.ev, lock=dict(self.lock, **change)))
        doc = deepcopy(self.doc)
        runs = doc["lock"]["task"]["run_details"]["run_history"]["runs"]
        runs.append(dict(runs[0], id=str(uuid.uuid4())))
        self.reject(doc)

    def test_time_and_order_still_come_from_pinned_driver(self):
        self.reject(self.doc, remaining=968)
        self.reject(self.doc, estimate=790)
        self.reject(self.doc, people=fixture.PEOPLE[2:4])
        self.reject(self.doc, people=fixture.PEOPLE[:4], remaining=1379)
        late = pair_lock(self.now, self.ev, age=600)
        late["now"] = (self.now-timedelta(minutes=9)).isoformat()
        self.reject(dict(evidence=self.ev, lock=late), remaining=1500)
        result = self.charge(self.doc, people=fixture.PEOPLE[:4], remaining=1380, estimate=1200)
        self.assertEqual(len(result["paths"]), 4)
