from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import coordinator_health as health


class CoordinatorHealth(unittest.TestCase):
    def setUp(self):
        self.runs = [dict(id=str(i), scheduled_for=f"2026-12-27T1{i+1}:18:26Z",
                          started_at=f"2026-12-27T1{i}:54:44Z",
                          completed_at=f"2026-12-27T1{i}:56:00Z",
                          recorded_status="completed") for i in range(3)]
        self.task = dict(id=health.TASK, run_details=dict(run_history=dict(runs=self.runs)))

    def report(self, events=(), pending=True):
        return health.summarize(self.task, pending, lambda since: events)

    def test_two_quiet_completions_while_pending(self):
        self.runs[-1].update(recorded_status="in_progress", completed_at=None)
        self.assertEqual(self.report()["state"], "alert")
        self.assertEqual(self.report(pending=False)["state"], "idle")

    def test_use_actual_start_and_distinguish_request_from_receipt(self):
        result = self.report([(health.utc("2026-12-27T12:55:10Z"), "verification_requests")])
        self.assertEqual(result["state"], "activity")
        self.assertEqual(result["windows"][0]["original_receipts"], 0)
        self.assertEqual(result["windows"][0]["verification_requests"], 1)
        self.assertEqual(self.report([(health.utc("2026-12-27T11:55:10Z"), "sheet_receipts")])["state"], "watch")

    def test_unknown_and_overlapping_history(self):
        self.runs[1]["completed_at"] = None
        self.assertEqual(self.report()["state"], "insufficient_history")
        self.runs[1]["completed_at"] = self.runs[2]["started_at"]
        with self.assertRaises(ValueError):
            self.report()

    def test_gaps_are_flagged_without_crediting_unknown_work(self):
        result = self.report([(health.utc("2026-12-27T12:45:44Z"), "verification_requests")])
        self.assertEqual(result["windows"][0]["unattributed_events_before_start"], 1)
        self.assertEqual(result["windows"][0]["verification_requests"], 0)
        self.assertEqual(result["consecutive_windows_without_activity"], 0)
        self.assertEqual(result["state"], "alert")
