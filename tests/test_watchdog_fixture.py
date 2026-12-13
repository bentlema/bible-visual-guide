import sys
import tempfile
import threading
import unittest
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from watchdog_fixture import Recovery, transaction
from watchdog_policy import RecoveryError


class RecoveryTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.now = 10
        self.head = "a" * 40
        self.s = Recovery.create(Path(tmp.name) / "private", b"fixture", lambda: self.now, self.head, lambda: self.now)
        self.scheduler = self.s.scheduler
        self.original = self.s.original("000006", "r", 1, self.head, "review")
        self.op = self.original["id"]
        self.seq = 0
        self.check()

    def rev(self):
        return self.s.read()["revision"]

    def check(self, **overrides):
        self.seq += 1
        args = dict(sequence=self.seq, head=self.head, op=self.op, backlog=True, published=False,
                    writer_clear=True, delivery_clear=True)
        self.s.checkpoint(self.rev(), **{**args, **overrides})

    def event(self, status="failed", bind=None, start=1, seq=1):
        return self.scheduler.receipt(bind or self.original, "r", start, status, self.now, seq)

    def row(self):
        return self.s.read()["operations"][self.op]

    def reserve(self):
        self.s.observe(self.rev(), self.event())
        self.now += 3600
        return self.s.reserve(self.rev(), self.op)

    def count(self, table):
        with transaction(self.scheduler.path) as db:
            return db.execute("SELECT COUNT(*) FROM " + table).fetchone()[0]

    def restart(self):
        self.s = Recovery(self.s.path, self.scheduler, lambda: self.now, lambda: self.now)

    def test_running_failure_backoff_and_competing_ticks(self):
        self.s.observe(self.rev(), self.event("running"))
        self.now = 10000
        failure = self.event(seq=2)
        self.check()
        self.s.observe(self.rev(), failure)
        self.now += 3599
        self.s.observe(self.rev(), failure)
        with self.assertRaises(RecoveryError):
            self.s.reserve(self.rev(), self.op)
        self.now += 1
        expected = self.rev()
        barrier = threading.Barrier(2)

        def tick():
            barrier.wait()
            try:
                self.s.reserve(expected, self.op)
                return True
            except RecoveryError:
                return False

        with ThreadPoolExecutor(2) as pool:
            self.assertCountEqual([f.result() for f in [pool.submit(tick), pool.submit(tick)]],
                                  [True, False])
        self.assertEqual(self.count("deliveries"), 0)

    def test_lost_ack_restart_authenticated_start_and_budget(self):
        self.reserve()
        self.restart()
        for number in (1, 2):
            with self.assertRaises(TimeoutError):
                self.s.dispatch(self.rev(), self.op, lose_ack=True)
            self.restart()
            self.s.dispatch(self.rev(), self.op)
            self.assertEqual(self.count("deliveries"), number)
            binding = self.row()["attempts"][-1]["binding"]
            self.now += 1
            start = self.now
            failure = self.event(bind=binding, start=start)
            self.check()
            forged = dict(failure[0], start=1), failure[1]
            with self.assertRaises(RecoveryError):
                self.s.observe(self.rev(), forged)
            self.s.observe(self.rev(), failure)
            self.now += 1
            self.s.observe(self.rev(), failure)
            with self.assertRaises(RecoveryError):
                self.s.observe(self.rev(), self.event("completed"))
            alias = self.s.original("000006", "r", start, self.head, "review")
            with self.assertRaises(RecoveryError):
                self.s.observe(self.rev(), self.event(bind=alias, start=start))
            self.restart()
            if number == 1:
                self.assertEqual(self.row()["next_retry"], start + 7200)
                self.now = start + 7200
                self.s.reserve(self.rev(), self.op)
        self.assertEqual(self.row()["reason"], "retry limit")
        self.check()
        self.s.reconcile(self.rev(), self.op)
        with self.assertRaises(RecoveryError):
            self.s.reserve(self.rev(), self.op)
        key, = self.s.read()["outbox"]
        with self.assertRaises(TimeoutError):
            self.s.deliver_alert(self.rev(), key, lose_ack=True)
        self.restart()
        self.s.deliver_alert(self.rev(), key)
        self.assertEqual(self.count("alerts"), 1)
        self.assertEqual(self.count("requests"), 3)  # Two schedule calls and one alert call.
        self.assertTrue(self.s.read()["outbox"][key]["delivered"])

    def test_unknown_delivery_holds_slot_across_head_change(self):
        old_token = self.reserve()
        self.s.uncertain(self.rev(), self.op)
        other = self.s.original("000003", "r", 1, "b" * 40, "engineering")
        self.check(head=other["head"], op=other["id"])
        self.s.observe(self.rev(), self.event(bind=other))
        self.now += 3600
        with self.assertRaises(RecoveryError):
            self.s.reserve(self.rev(), other["id"])
        with self.assertRaises(RecoveryError):
            self.s.publish(self.rev(), self.op, old_token, "c" * 40)
        self.check(head=other["head"])
        self.s.reconcile(self.rev(), self.op)
        self.assertEqual(self.row()["phase"], "superseded")
        with self.assertRaises(RecoveryError):
            self.scheduler.accept(self.row()["attempts"][-1]["binding"], self.now)
        self.s.reserve(self.rev(), other["id"])

    def test_authenticated_late_start_reconciles_and_empty_failure_releases(self):
        self.reserve()
        with self.assertRaises(TimeoutError):
            self.s.dispatch(self.rev(), self.op, lose_ack=True)
        self.s.uncertain(self.rev(), self.op)
        attempt = self.row()["attempts"][-1]["binding"]
        self.check(backlog=False)
        self.s.observe(self.rev(), self.event(bind=attempt, start=self.now))
        self.assertFalse(self.row()["held"])
        self.assertEqual((self.row()["phase"], self.row()["terminal"]), ("done", "failed"))

    def test_expected_head_publication_and_stale_receipts(self):
        self.original = self.s.original("000003", "r", 1, self.head, "engineering")
        self.op = self.original["id"]
        self.check()
        token = self.reserve()
        self.check(backlog=False)
        with self.assertRaises(RecoveryError):
            self.s.dispatch(self.rev(), self.op)
        self.check()
        self.s.dispatch(self.rev(), self.op)
        attempt = self.row()["attempts"][-1]["binding"]
        self.assertEqual(self.count("deliveries"), 1)
        start = self.now
        with self.assertRaises(RecoveryError):
            self.s.observe(self.rev(), self.event("running", attempt, start - 1))
        self.s.observe(self.rev(), self.event("running", attempt, start, 2))
        with self.assertRaises(RecoveryError):
            self.s.observe(self.rev(), self.event("failed", attempt, start, 1))
        with self.assertRaises(RecoveryError):
            self.s.publish(self.rev(), self.op, "wrong", "d"*40)
        old = self.rev()
        self.s.publish(old, self.op, token, "d"*40)
        with self.assertRaises(RecoveryError):
            self.check(head=self.head)
        with self.assertRaises(RecoveryError):
            self.check(head="d"*40, sequence=1)
        for revision in (old, self.rev()):
            with self.assertRaises(RecoveryError):
                self.s.publish(revision, self.op, token, "e"*40)

    def test_clock_jump_and_manual_reopen_keep_history(self):
        self.reserve()
        self.s.uncertain(self.rev(), self.op)
        self.check(writer_clear=False)
        with self.assertRaises(RecoveryError):
            self.s.reconcile(self.rev(), self.op)
        self.s.reference_clock = lambda: self.now - 10000
        with self.assertRaises(RecoveryError):
            self.check()
        self.restart()
        self.check()
        self.s.reconcile(self.rev(), self.op)
        self.assertEqual(self.row()["next_retry"], self.now + 7200)
        self.now += 7200
        self.s.reserve(self.rev(), self.op)
        self.s.uncertain(self.rev(), self.op)
        self.assertEqual(len(self.s.read()["outbox"]), 2)

    def test_unresolved_checkpoint_prevents_other_dispatch_before_registration(self):
        self.reserve()
        self.check(op="another-operation", delivery_clear=None)
        with self.assertRaises(RecoveryError):
            self.s.dispatch(self.rev(), self.op)
        self.assertEqual(self.count("deliveries"), 0)

    def test_future_receipt_is_rejected(self):
        failure = self.scheduler.receipt(self.original, "r", 1, "failed", self.now + 1, 1)
        with self.assertRaises(RecoveryError):
            self.s.observe(self.rev(), failure)

    def test_overdue_needs_fresh_ownership_and_terminal_proof(self):
        self.s.observe(self.rev(), self.event("overdue"))
        with self.assertRaises(RecoveryError):
            self.s.reconcile(self.rev(), self.op)
        self.check()
        self.now += 10
        self.s.observe(self.rev(), self.event(seq=2))
        self.assertEqual(self.row()["next_retry"], self.now + 3600)

    def test_unavailable_scheduler_opens_durable_circuit(self):
        self.reserve()
        self.scheduler.path.rename(self.scheduler.path.with_suffix(".offline"))
        self.s.dispatch(self.rev(), self.op)
        self.restart()
        self.assertTrue(self.row()["held"])
        self.assertEqual(self.row()["phase"], "blocked")
        with self.assertRaises(RecoveryError):
            self.s.dispatch(self.rev(), self.op)
        self.assertEqual(len(self.s.read()["outbox"]), 1)

    def test_late_failed_retry_waits_for_fresh_ownership(self):
        self.reserve()
        self.s.dispatch(self.rev(), self.op)
        self.s.uncertain(self.rev(), self.op)
        binding = self.row()["attempts"][-1]["binding"]
        terminal = self.event(bind=binding, start=self.now)
        self.s.observe(self.rev(), terminal)
        self.assertTrue(self.row()["held"])
        self.assertEqual(self.row()["phase"], "blocked")
        self.check()
        self.s.observe(self.rev(), terminal)
        self.assertFalse(self.row()["held"])
        self.assertEqual(self.row()["phase"], "waiting")
