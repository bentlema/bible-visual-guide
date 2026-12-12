"""No actual scheduler calls: watchdog policy and restart persistence."""
import importlib.util
import json
from pathlib import Path
import unittest

spec = importlib.util.spec_from_file_location("watchdog_policy", Path(__file__).resolve().parents[1] / "scripts/watchdog_policy.py")
w = importlib.util.module_from_spec(spec)
spec.loader.exec_module(w)


class WatchdogPolicyTests(unittest.TestCase):
    def setUp(self):
        self.head = "a"*40
        self.s = w.initial()
        self.args = dict(task="000006", original_run="r", original_start=1, head=self.head,
            action="review", current_head=self.head, run="r", start=1, status="failed",
            backlog=True, published=False, writer_clear=True, delivery_clear=True)
        self.s, self.op = self.observe(self.s, 10)

    def observe(self, s, now, **kw):
        return w.observe(s, s["revision"], now, **{**self.args, **kw})

    def reserve(self, s, now, fence="b"*64):
        return w.reserve(s, s["revision"], now, self.op, current_head=self.head,
                         writer_clear=True, delivery_clear=True, fence=fence)

    def ack(self, s, now, fence="b"*64, run="r", start=3611):
        return w.acknowledge(s, s["revision"], now, self.op, fence=fence, run=run, start=start)

    def test_exact_head_completion_and_supersession(self):
        for kw, phase in (({"published":True}, "done"), ({"current_head":"c"*40}, "superseded")):
            s, _ = self.observe(self.s, 11, **kw)
            self.assertEqual(s["operations"][self.op]["phase"], phase)

    def test_retry_backoff_persists_across_restart(self):
        s = json.loads(json.dumps(self.s))
        with self.assertRaises(w.RecoveryError):
            self.reserve(s, 3609)
        s = self.reserve(s, 3610)
        s = self.ack(s, 3611)
        s, _ = self.observe(s, 3620, start=3611)
        with self.assertRaises(w.RecoveryError):
            self.reserve(s, 10819, "c"*64)
        s = self.reserve(s, 10820, "c"*64)
        s = self.ack(s, 10821, "c"*64, start=10821)
        s, _ = self.observe(s, 10830, start=10821)
        self.assertEqual(s["operations"][self.op]["phase"], "blocked")
        s = w.alert_once(s, s["revision"], 10831, self.op)
        with self.assertRaises(w.RecoveryError):
            w.alert_once(s, s["revision"], 10832, self.op)

    def test_same_run_id_old_start_cannot_satisfy_retry(self):
        s = self.ack(self.reserve(self.s, 3610), 3611)
        s, _ = self.observe(s, 3612, start=1)
        self.assertEqual(s["operations"][self.op]["phase"], "blocked")

    def test_lost_ack_blocks_replay(self):
        s = self.reserve(self.s, 3610)
        s, _ = self.observe(s, 3611)
        self.assertEqual(s["operations"][self.op]["phase"], "blocked")
        with self.assertRaises(w.RecoveryError):
            self.reserve(s, 99999)

    def test_stale_revision_and_clock(self):
        s = self.reserve(self.s, 3610)
        with self.assertRaises(w.RecoveryError):
            w.reserve(s, self.s["revision"], 3611, self.op, current_head=self.head,
                      writer_clear=True, delivery_clear=True, fence="c"*64)
        with self.assertRaises(w.RecoveryError):
            self.observe(s, 1)

    def test_unreconciled_writer_and_worker_excluded(self):
        s, _ = self.observe(self.s, 11, writer_clear=False)
        self.assertEqual(s["operations"][self.op]["phase"], "blocked")
        with self.assertRaises(w.RecoveryError):
            self.observe(self.s, 11, task="000004")

    def test_duplicate_ack_and_fence_mismatch(self):
        s = self.reserve(self.s, 3610)
        with self.assertRaises(w.RecoveryError):
            self.ack(s, 3611, "c"*64)
        s = self.ack(s, 3611)
        with self.assertRaises(w.RecoveryError):
            self.ack(s, 3612)
