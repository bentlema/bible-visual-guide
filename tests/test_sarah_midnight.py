import copy
import json
from contextlib import contextmanager
from pathlib import Path
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import reconcile_sarah_midnight as repair


class RecoveryTests(unittest.TestCase):
    def setUp(self):
        # Match the actual expired row independently of the current live ledger.
        evidence = json.loads((ROOT / repair.INCIDENT).read_text())
        self.old_run = evidence["last_run"]["id"]
        self.directory = tempfile.TemporaryDirectory()
        self.addCleanup(self.directory.cleanup)
        self.root = Path(self.directory.name)
        self.queue = repair.PortraitQueue(self.root, now=lambda: "2026-12-11T08:00:00Z")
        for path in [repair.INCIDENT, repair.SCRIPT]:
            dst = self.root / path
            dst.parent.mkdir(parents=True, exist_ok=True)
            dst.write_bytes((ROOT / path).read_bytes())
        review = {"reviewer": "000006", "decision": "ready-zero-call-recovery", "scheduler_run": "00000000-0000-4000-8000-000000000006",
                  "incident": self.queue.pin(repair.INCIDENT), "adapter": self.queue.pin(repair.SCRIPT)}
        (self.root / repair.REVIEW).write_text(json.dumps(review))
        self.row = json.loads((ROOT / "tests/fixtures/sarah-expired-dispatch.json").read_text())
        self.state = {"assignments": {"sarah": copy.deepcopy(self.row), "lot": {"state": "saved"}}}

        @contextmanager
        def transition():
            yield self.state, {"sarah": self.row}, "a" * 40
        self.queue.transition = transition

    def test_reconciliation_preserves_attempt_and_prevents_replay(self):
        result = repair.reconcile(self.queue)
        self.assertNotEqual(result["id"], self.row["id"])
        self.assertEqual(result["run"], self.old_run)
        self.assertEqual(self.state["retired_zero_call_assignments"][self.row["id"]]["assignment"], self.row)
        self.assertEqual(self.state["assignments"]["lot"], {"state": "saved"})
        with self.assertRaises(repair.q.QueueError):
            repair.reconcile(self.queue)

    def test_changed_evidence_or_existing_original_stops(self):
        path = self.root / repair.BASE / "originals/sarah.png"
        path.parent.mkdir(parents=True)
        path.touch()
        with self.assertRaises(repair.q.QueueError):
            repair.reconcile(self.queue)
        path.unlink()
        (self.root / repair.INCIDENT).write_text("{}")
        with self.assertRaises(repair.q.QueueError):
            repair.reconcile(self.queue)
        self.assertEqual(self.state["assignments"]["sarah"], self.row)
