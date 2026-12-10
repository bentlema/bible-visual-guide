import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from phase4_preflight import QueueError, planned_limits


class Phase4BudgetTests(unittest.TestCase):
    def setUp(self):
        self.earlier = [{"reserved_at": "2026-12-07T20:00:00Z"} for _ in range(6)]
        self.today = [{"reserved_at": "2026-12-10T20:00:00Z"} for _ in range(13)]
        self.now = "2026-12-10T23:59:00-07:00"

    def test_day_limit_is_inclusive_and_lower_platform_limit_wins(self):
        for platform, expected in [(None, 54), (100, 54), (48, 35), (20, 7), (12, 0), (0, 0)]:
            with self.subTest(platform=platform):
                result = planned_limits(self.earlier + self.today, self.now, platform)
                self.assertEqual(result["available_today"], expected)
                self.assertEqual(result["max_generation_calls_total"], 67)
                self.assertEqual(result["max_generation_calls_per_run"], 1)

    def test_full_test_counts_each_tranche_once(self):
        from phase4_preflight import FINAL_52, PHASE_4, TEST_03, next_batch
        attempts = self.earlier + self.today
        first = planned_limits(attempts, self.now, None, next_batch(TEST_03))
        second = planned_limits(attempts + self.today[:1] * 48, self.now, None, next_batch(PHASE_4))
        self.assertEqual((first["max_new_calls"], second["max_new_calls"]), (48, 52))
        self.assertEqual(second["max_generation_calls_total"], len(attempts) + 100)
        with self.assertRaises(QueueError):
            next_batch(FINAL_52)

    def test_reservation_spanning_midnight_protects_both_days(self):
        self.today[0]["authorized_at"] = "2026-12-11T07:01:00Z"
        attempts = self.earlier + self.today
        self.assertEqual(planned_limits(attempts, self.now, 48)["earlier_calls_on_day"], 13)
        tomorrow = "2026-12-11T00:02:00-07:00"
        self.assertEqual(planned_limits(attempts, tomorrow, 48)["earlier_calls_on_day"], 1)

    def test_invalid_limits_fail(self):
        for rows, cap in [(self.earlier + self.today, -1), (self.earlier + self.today, True)]:
            with self.assertRaises(QueueError):
                planned_limits(rows, self.now, cap)


class Phase4EvidenceTests(unittest.TestCase):
    def test_manifest_mutations_and_duplicates_are_rejected(self):
        import json
        import tempfile
        from phase4_preflight import MANIFEST, check_manifest, fingerprint

        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            manifest = root / MANIFEST
            review = root / "production/editorial/trial-review.json"
            plan = root / "catalog/genesis-scene-plan.json"
            for f in (manifest, review, plan):
                f.parent.mkdir(parents=True, exist_ok=True)
            plans, rows = [], []
            for n in range(48):
                sid = f"genesis-{n+1:03}-v001-v002"
                plans.append(dict(id=sid, chapter=n + 1, verse_start=1, verse_end=2, status="not_queued"))
                row = dict(id=sid, production_sequence=f"VBG-{21+n:06}")
                for key in ("brief", "prompt", "scene_spec"):
                    name = f"{sid}-{key}"
                    (root / name).write_text(name)
                    row[key] = fingerprint(root, name)
                rows.append(row)
            plan.write_text(json.dumps({"scenes": plans}))

            def attest():
                manifest.write_text(json.dumps({"scenes": rows}))
                review.write_text(json.dumps({"author": "author", "reviewer": "reviewer", "decision": "ready",
                                             "manifest": fingerprint(root, MANIFEST)}))

            state = {"scenes": []}
            attest()
            self.assertEqual(check_manifest(root, state, review), fingerprint(root, MANIFEST))
            (root / rows[0]["prompt"]["path"]).write_text("changed")
            with self.assertRaisesRegex(QueueError, "Changed prompt"):
                check_manifest(root, state, review)
            (root / rows[0]["prompt"]["path"]).write_text(rows[0]["prompt"]["path"])
            rows[1]["id"] = rows[0]["id"]
            attest()
            with self.assertRaisesRegex(QueueError, "duplicate scene"):
                check_manifest(root, state, review)
            manifest.write_text(manifest.read_text() + "\n")
            with self.assertRaisesRegex(QueueError, "exact manifest bytes"):
                check_manifest(root, state, review)
