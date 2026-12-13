import multiprocessing
import os
import signal
import sqlite3
from contextlib import contextmanager, closing
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from fixture_git import REF, git
from watchdog_fixture import Recovery, transaction
from watchdog_git_fixture import GitRecovery, WitnessedGitRecovery, REF_HOOK, _settle_ref
from watchdog_policy import RecoveryError


class GitFixtureCase(unittest.TestCase):
    service_type = GitRecovery

    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        root = Path(tmp.name)
        self.work = root / "client"
        self.work.mkdir()
        git(self.work, "init", "-q", "-b", "portrait-fixture")
        git(self.work, "config", "user.name", "Fixture")
        git(self.work, "config", "user.email", "fixture@example.invalid")
        self.parent = self.commit("initial")
        self.now = 10
        self.s = self.service_type.create(root / "private", b"fixture", lambda: self.now,
                                    self.parent, lambda: self.now)
        if isinstance(self.s, WitnessedGitRecovery):
            self.s.attach_witness(root / "private.authority" / "witness.db", provision=True)
        git(self.work, "clone", "-q", "--bare", "--no-local", ".", self.s.bare)
        hook = self.s.bare / "hooks/reference-transaction"
        hook.write_text(REF_HOOK)
        hook.chmod(0o700)
        self.child = self.commit("result")
        git(self.s.bare, "fetch", "-q", self.work, self.child)
        self.orig = self.s.original("000003", "r", 1, self.parent, "engineering")
        self.op = self.orig["id"]
        self.check(self.parent, 1)
        self.observe(self.orig, "failed", 1)
        self.now += 3600

    def commit(self, value):
        (self.work / "engineering.txt").write_text(value)
        git(self.work, "add", "engineering.txt")
        git(self.work, "commit", "-qm", value)
        return git(self.work, "rev-parse", "HEAD")

    def rev(self):
        return self.s.read()["revision"]

    def check(self, head, seq):
        self.s.checkpoint(self.rev(), head, self.op, sequence=seq, backlog=True, published=False,
                          writer_clear=True, delivery_clear=True)

    def observe(self, binding, status, start):
        receipt = self.s.scheduler.receipt(binding, "r", start, status, self.now, 1)
        self.s.observe(self.rev(), receipt)

    def writer(self):
        token = self.s.reserve(self.rev(), self.op)
        self.s.dispatch(self.rev(), self.op)
        binding = self.s.read()["operations"][self.op]["attempts"][-1]["binding"]
        self.observe(binding, "running", self.now)
        return token

    def replace_writer(self):
        old_token = self.writer()
        old_binding = self.s.read()["operations"][self.op]["attempts"][-1]["binding"]
        self.now += 1
        terminal = self.s.scheduler.receipt(old_binding, "r", self.now - 1, "failed", self.now, 2)
        self.check(self.parent, 2)
        self.s.observe(self.rev(), terminal)
        self.now += 7200
        return old_token, self.writer()

    def move(self):
        _settle_ref(self.s.bare, self.parent, self.child)


class GitPublicationTests(GitFixtureCase):
    def test_branch_moves_before_admission(self):
        self.move()
        with self.assertRaises(RecoveryError):
            self.s.reserve(self.rev(), self.op)
        self.check(self.child, 2)
        with self.assertRaises(RecoveryError):
            self.s.reserve(self.rev(), self.op)

    def test_move_after_reservation_suppresses_scheduler_effect(self):
        self.s.reserve(self.rev(), self.op)
        self.move()
        with self.assertRaises(RecoveryError):
            self.s.dispatch(self.rev(), self.op)
        with transaction(self.s.scheduler.path) as db:
            self.assertEqual(db.execute("SELECT count(*) FROM requests").fetchone()[0], 0)

    def test_ref_locked_at_admission(self):
        eligible = self.s._eligible
        def contend(state, op):
            eligible(state, op)
            with self.assertRaises(subprocess.CalledProcessError):
                self.move()
        with patch.object(self.s, "_eligible", contend):
            self.s.reserve(self.rev(), self.op)
        self.assertEqual(self.s.git_head(), self.parent)

    def crash(self, after_git, rewind_pending=False):
        token = self.writer()
        rev = self.rev()
        def publisher():
            original_git = git
            def stop_after_update(root, *args):
                answer = original_git(root, *args)
                if "update-ref" in args:
                    os._exit(75)
                return answer
            if after_git:
                with patch("watchdog_git_fixture.git", stop_after_update):
                    self.s.publish(rev, self.op, token, self.child)
            else:
                with patch.object(self.s, "finish", lambda _: os._exit(75)):
                    self.s.publish(rev, self.op, token, self.child)
        proc = multiprocessing.get_context("fork").Process(target=publisher)
        proc.start()
        proc.join(10)
        self.assertEqual(proc.exitcode, 75)
        self.s = GitRecovery(self.s.path, self.s.scheduler, lambda: self.now, lambda: self.now)
        self.assertEqual(self.s.git_head(), self.child if after_git else self.parent)
        self.assertEqual(self.rev(), rev + 1)
        with self.assertRaises(RecoveryError):
            self.check(self.s.git_head(), 2)
        if rewind_pending:
            git(self.s.bare, "-c", "core.hooksPath=/dev/null", "update-ref", REF, self.parent, self.child)
        self.s.finish(self.rev())
        with transaction(self.s.scheduler.path) as db:
            self.assertEqual(db.execute("SELECT count(*) FROM deliveries").fetchone(), (1,))
        attempt = self.s.read()["operations"][self.op]["attempts"][-1]
        self.assertEqual(attempt["published"], self.s.git_head())
        self.assertEqual(self.s.git_head(), self.child)
        self.assertFalse((self.s.bare / "fixture-permits").exists())
        with self.assertRaises(RecoveryError):
            self.s.finish(self.rev())

    def test_crash_before_git(self):
        self.crash(False)

    def test_crash_after_git_before_sql_ack(self):
        self.crash(True)

    def test_privileged_rewind_before_ack_reapplies_child(self):
        self.crash(True, rewind_pending=True)

    def test_competing_child_after_admission_holds_intent(self):
        token = self.writer()
        with patch.object(self.s, "finish", side_effect=TimeoutError):
            with self.assertRaises(TimeoutError):
                self.s.publish(self.rev(), self.op, token, self.child)
        git(self.work, "checkout", "-q", "--detach", self.parent)
        sibling = self.commit("independent edit")
        git(self.s.bare, "fetch", "-q", self.work, sibling)
        _settle_ref(self.s.bare, self.parent, sibling)
        with self.assertRaisesRegex(RecoveryError, "Divergent"):
            self.s.finish(self.rev())
        with self.assertRaises(RecoveryError):
            self.check(sibling, 2)
        self.assertEqual(self.s.git_head(), sibling)
        self.assertEqual(self.s.read()["git_intent"]["child"], self.child)

    def test_replaced_fence_on_same_head_and_alternate_backend(self):
        old_token, new_token = self.replace_writer()
        with self.assertRaises(RecoveryError):
            self.s.publish(self.rev(), self.op, old_token, self.child)
        simulated = Recovery(self.s.path, self.s.scheduler, lambda: self.now, lambda: self.now)
        with self.assertRaises(RecoveryError):
            simulated.publish(self.rev(), self.op, new_token, self.child)
        self.s.publish(self.rev(), self.op, new_token, self.child)
        self.assertEqual(self.s.git_head(), self.child)

    def test_superseded_writer_and_privileged_restore(self):
        token = self.writer()
        self.move()
        self.check(self.child, 2)
        with self.assertRaises(RecoveryError):
            self.s.publish(self.rev(), self.op, token, self.child)
        with self.assertRaises(subprocess.CalledProcessError):
            git(self.s.bare, "update-ref", REF, self.parent, self.child)
        # An administrator can bypass hooks. The surviving DB rejects the rewind.
        git(self.s.bare, "-c", "core.hooksPath=/dev/null", "update-ref", REF, self.parent)
        with self.assertRaises(RecoveryError):
            self.check(self.parent, 3)
        with self.assertRaises(RecoveryError):
            self.s.publish(self.rev(), self.op, token, self.child)

    def test_revocation_before_admission(self):
        token = self.writer()
        attempt = self.s.read()["operations"][self.op]["attempts"][-1]
        self.s.scheduler.revoke(attempt["fence"])
        self.assert_denied(token)

    def test_terminal_before_admission(self):
        token = self.writer()
        attempt = self.s.read()["operations"][self.op]["attempts"][-1]
        self.s.scheduler.receipt(attempt["binding"], "r", self.now, "failed", self.now, 2)
        self.assert_denied(token)

    def assert_denied(self, token):
        rev = self.rev()
        with self.assertRaisesRegex(RecoveryError, "no longer running"):
            self.s.publish(rev, self.op, token, self.child)
        self.assertEqual(self.rev(), rev)
        self.assertEqual(self.s.git_head(), self.parent)

    def test_scheduler_barrier_through_recovery_commit(self):
        token = self.writer()
        fence = self.s.read()["operations"][self.op]["attempts"][-1]["fence"]
        original = transaction

        @contextmanager
        def probe(path):
            with original(path) as db:
                yield db
                if path == self.s.path:
                    # Recovery row inserted, but its transaction is still open.
                    with closing(sqlite3.connect(self.s.scheduler.path, timeout=0)) as contender:
                        with self.assertRaisesRegex(sqlite3.OperationalError, "locked"):
                            contender.execute("INSERT INTO revoked VALUES (?)", (fence,))

        rev = self.rev()
        with patch("watchdog_fixture.transaction", probe), patch.object(self.s, "finish"):
            self.s.publish(rev, self.op, token, self.child)
        self.s.scheduler.revoke(fence)
        self.s.finish(self.rev())
        self.assertEqual(self.s.git_head(), self.child)

    def test_dead_owner_after_scheduler_effect(self):
        self.s.reserve(self.rev(), self.op)
        rev = self.rev()
        accept = self.s.scheduler.accept

        def stop(binding, now):
            accept(binding, now)
            os.kill(os.getpid(), signal.SIGKILL)

        with patch.object(self.s.scheduler, "accept", stop):
            proc = multiprocessing.get_context("fork").Process(
                target=self.s.dispatch, args=(rev, self.op))
            proc.start()
            proc.join(10)
        self.assertEqual(proc.exitcode, -signal.SIGKILL)
        lock = self.s.bare / (REF + ".lock")
        self.assertTrue(lock.samefile(self.s.path.parent / "engineering-ref-owner"))
        self.assertEqual(self.rev(), rev)
        self.s.dispatch(rev, self.op)
        self.assertFalse(lock.exists())
        with transaction(self.s.scheduler.path) as db:
            for table in ("requests", "deliveries"):
                self.assertEqual(db.execute(f"SELECT count(*) FROM {table}").fetchone(), (1,))

    def test_foreign_lock_preserved(self):
        lock = self.s.bare / (REF + ".lock")
        lock.write_bytes(b"another writer")
        with self.assertRaisesRegex(RecoveryError, "another owner"):
            self.s.reserve(self.rev(), self.op)
        self.assertEqual(lock.read_bytes(), b"another writer")

    def test_restoring_recovery_only_can_duplicate_same_tip_dispatch(self):
        backup = self.s.path.read_bytes()
        self.s.reserve(self.rev(), self.op)
        self.s.dispatch(self.rev(), self.op)
        self.s.path.write_bytes(backup)
        self.s.reserve(self.rev(), self.op)
        self.s.dispatch(self.rev(), self.op)
        with transaction(self.s.scheduler.path) as db:
            self.assertEqual(db.execute("SELECT count(DISTINCT id) FROM deliveries").fetchone(), (2,))
        self.assertEqual(self.s.git_head(), self.parent)


class WitnessedPublicationTests(GitFixtureCase):
    service_type = WitnessedGitRecovery

    def test_finish_without_intent_preserves_running_writer(self):
        token = self.writer()
        revision = self.rev()
        state = self.s.read()
        with transaction(self.s.witness) as db:
            seal = db.execute("SELECT revision,digest,pending FROM anchor").fetchone()
        with self.assertRaisesRegex(RecoveryError, "No matching Git intent"):
            self.s.finish(revision)
        with transaction(self.s.witness) as db:
            self.assertEqual(db.execute("SELECT revision,digest,pending FROM anchor").fetchone(), seal)
        self.assertEqual(self.s.read(), state)
        self.assertEqual(self.s.git_head(), self.parent)
        self.s.publish(revision, self.op, token, self.child)
        self.assertEqual(self.s.git_head(), self.child)
        self.assertEqual(self.s.read()["heads"], [self.parent, self.child])
        with self.s.scheduler.open_store() as db:
            for table in ("requests", "deliveries"):
                self.assertEqual(db.execute(f"SELECT count(*) FROM {table}").fetchone(), (1,))

    def check_scheduler_rollback_at_settlement(self, *, admitted):
        scheduler = self.s.scheduler
        before_delivery = scheduler.path.read_bytes()
        token = self.writer()
        if admitted:
            with patch.object(self.s, "finish"):
                self.s.publish(self.rev(), self.op, token, self.child)
        state = self.s.read()
        revision = self.rev()
        matching = scheduler.path.read_bytes()
        with transaction(self.s.witness) as db:
            seal = db.execute("SELECT revision,digest,pending FROM anchor").fetchone()

        scheduler.path.write_bytes(before_delivery)
        with patch("watchdog_git_fixture._settle_ref") as settle:
            with self.assertRaisesRegex(RecoveryError, "Scheduler restore"):
                self.s.finish(revision)
            settle.assert_not_called()
        with transaction(self.s.witness) as db:
            self.assertEqual(db.execute("SELECT revision,digest,pending FROM anchor").fetchone(), seal)
        self.assertEqual(self.s.read(), state)
        self.assertEqual(self.s.git_head(), self.parent)

        scheduler.path.write_bytes(matching)
        with scheduler.open_store() as db:
            for table in ("requests", "deliveries"):
                self.assertEqual(db.execute(f"SELECT count(*) FROM {table}").fetchone(), (1,))
        if admitted:
            self.s.finish(revision)
        else:
            self.s.publish(revision, self.op, token, self.child)
        self.assertEqual(self.s.git_head(), self.child)
        self.assertEqual(self.s.read()["heads"], [self.parent, self.child])

    def test_scheduler_restore_precedes_missing_intent(self):
        self.check_scheduler_rollback_at_settlement(admitted=False)

    def test_scheduler_restore_preserves_admitted_settlement(self):
        self.check_scheduler_rollback_at_settlement(admitted=True)

    def test_lost_git_ack_holds_even_when_child_is_visible(self):
        token = self.writer()

        def lose_ack(bare, parent, child):
            _settle_ref(bare, parent, child)
            raise TimeoutError("ack lost")

        with patch("watchdog_git_fixture._settle_ref", side_effect=lose_ack):
            with self.assertRaises(TimeoutError):
                self.s.publish(self.rev(), self.op, token, self.child)
        self.assertEqual(self.s.git_head(), self.child)
        self.assertEqual(self.s.read()["git_intent"]["child"], self.child)
        with self.assertRaisesRegex(RecoveryError, "pending transition"):
            self.s.finish(self.rev())
        with transaction(self.s.witness) as db:
            self.assertEqual(db.execute("SELECT pending FROM anchor").fetchone(), (1,))

    def test_late_publication_preserves_valid_replacement(self):
        expired, current = self.replace_writer()
        revision = self.rev()
        with self.assertRaisesRegex(RecoveryError, "Writer lacks current fence"):
            self.s.publish(revision, self.op, expired, self.child)
        self.assertEqual(self.s.git_head(), self.parent)
        self.assertEqual(self.rev(), revision)
        with transaction(self.s.witness) as db:
            self.assertEqual(db.execute("SELECT revision,pending FROM anchor").fetchone(), (revision, 0))
        self.s.publish(revision, self.op, current, self.child)
        self.assertEqual(self.s.git_head(), self.child)
        self.assertEqual(self.s.read()["heads"], [self.parent, self.child])
        with self.assertRaises(RecoveryError):
            self.s.publish(self.rev(), self.op, current, self.child)
        with transaction(self.s.scheduler.path) as db:
            self.assertEqual(db.execute("SELECT count(*) FROM requests").fetchone(), (2,))

    def test_rejected_candidate_and_revocation_leave_witness_sealed(self):
        token = self.writer()
        revision = self.rev()
        grandchild = self.commit("later")
        git(self.s.bare, "fetch", "-q", self.work, grandchild)
        with self.assertRaisesRegex(RecoveryError, "exact direct child"):
            self.s.publish(revision, self.op, token, grandchild)
        attempt = self.s.read()["operations"][self.op]["attempts"][-1]
        self.s.scheduler.revoke(attempt["fence"])
        with self.assertRaisesRegex(RecoveryError, "no longer running"):
            self.s.publish(revision, self.op, token, self.child)
        with transaction(self.s.witness) as db:
            self.assertEqual(db.execute("SELECT revision,pending FROM anchor").fetchone(), (revision, 0))
        self.assertEqual(self.s.git_head(), self.parent)
        self.assertEqual(self.rev(), revision)

    def test_restored_service_and_scheduler_cannot_reuse_same_tip(self):
        backup = self.s.path.read_bytes()
        scheduler_backup = self.s.scheduler.path.read_bytes()
        self.s.reserve(self.rev(), self.op)
        self.s.dispatch(self.rev(), self.op)
        self.s.path.write_bytes(backup)
        with self.assertRaisesRegex(RecoveryError, "Witness mismatch"):
            self.s.reserve(self.rev(), self.op)
        with transaction(self.s.scheduler.path) as db:
            self.assertEqual(db.execute("SELECT count(*) FROM requests").fetchone(), (1,))
        self.s.scheduler.path.write_bytes(scheduler_backup)
        with self.assertRaisesRegex(RecoveryError, "Witness mismatch"):
            self.s.reserve(self.rev(), self.op)
        self.assertEqual(self.s.git_head(), self.parent)

    def test_death_after_effect_holds_on_restart(self):
        self.s.reserve(self.rev(), self.op)
        accept = self.s.scheduler.accept

        def stop(binding, now):
            accept(binding, now)
            os.kill(os.getpid(), signal.SIGKILL)

        with patch.object(self.s.scheduler, "accept", stop):
            proc = multiprocessing.get_context("fork").Process(
                target=self.s.dispatch, args=(self.rev(), self.op))
            proc.start()
            proc.join(10)
        self.assertEqual(proc.exitcode, -signal.SIGKILL)
        restarted = self.service_type(self.s.path, self.s.scheduler, self.s.clock, self.s.reference_clock)
        restarted.attach_witness(self.s.witness)
        with self.assertRaisesRegex(RecoveryError, "pending transition"):
            restarted.dispatch(self.rev(), self.op)
        with transaction(self.s.scheduler.path) as db:
            self.assertEqual(db.execute("SELECT count(*) FROM requests").fetchone(), (1,))

    def test_rewind_after_git_before_seal_cannot_reapply(self):
        token = self.writer()
        seal = self.s._seal_transition

        def interrupt(revision, raw):
            if self.s.git_head() == self.child:
                raise RuntimeError("lost seal")
            seal(revision, raw)

        with patch.object(self.s, "_seal_transition", interrupt):
            with self.assertRaisesRegex(RuntimeError, "lost seal"):
                self.s.publish(self.rev(), self.op, token, self.child)
        subprocess.run(["git", "-C", self.s.bare, "-c", "core.hooksPath=/dev/null",
                        "update-ref", REF, self.parent, self.child], check=True)
        with self.assertRaisesRegex(RecoveryError, "Witness mismatch"):
            self.s.finish(self.rev())
        self.assertEqual(self.s.git_head(), self.parent)

    def test_privileged_rewind_before_sql_ack_holds_intent(self):
        token = self.writer()

        def die_after_update(root, *args):
            result = git(root, *args)
            if "update-ref" in args:
                os._exit(75)
            return result

        with patch("watchdog_git_fixture.git", die_after_update):
            proc = multiprocessing.get_context("fork").Process(
                target=self.s.publish, args=(self.rev(), self.op, token, self.child))
            proc.start()
            proc.join(10)
        self.assertEqual(proc.exitcode, 75)
        self.assertEqual(self.s.git_head(), self.child)
        git(self.s.bare, "-c", "core.hooksPath=/dev/null", "update-ref", REF, self.parent, self.child)
        with self.assertRaisesRegex(RecoveryError, "pending transition"):
            self.s.finish(self.rev())
        self.assertEqual(self.s.git_head(), self.parent)
        self.assertEqual(self.s.read()["git_intent"]["child"], self.child)

    def test_identity_and_clean_restore(self):
        snapshot = self.s.path.read_bytes()
        other = self.work / "copied-witness.db"
        other.write_bytes(self.s.witness.read_bytes())
        with self.assertRaisesRegex(RecoveryError, "identity"):
            self.s.attach_witness(other)
        self.s.path.write_bytes(snapshot)
        self.s.reserve(self.rev(), self.op)

    def test_replaced_witness_inode_holds_matching_recovery(self):
        backup = self.work / "backup.db"
        backup.write_bytes(self.s.witness.read_bytes())
        backup.replace(self.s.witness)
        with self.assertRaisesRegex(RecoveryError, "identity"):
            self.s.reserve(self.rev(), self.op)

    def test_scheduler_only_restore_loses_accepted_delivery(self):
        self.s.reserve(self.rev(), self.op)
        snapshot = self.s.scheduler.path.read_bytes()
        self.s.dispatch(self.rev(), self.op)
        self.s.scheduler.path.write_bytes(snapshot)
        with self.assertRaisesRegex(RecoveryError, "Scheduler restore"):
            self.s.dispatch(self.rev(), self.op)
        with transaction(self.s.scheduler.path) as db:
            self.assertEqual(db.execute("SELECT count(*) FROM requests").fetchone(), (0,))

    def test_scheduler_restore_after_external_revocation(self):
        token = self.writer()
        snapshot = self.s.scheduler.path.read_bytes()
        attempt = self.s.read()["operations"][self.op]["attempts"][-1]
        self.s.scheduler.revoke(attempt["fence"])
        self.s.scheduler.path.write_bytes(snapshot)
        with self.assertRaisesRegex(RecoveryError, "Scheduler restore"):
            self.s.publish(self.rev(), self.op, token, self.child)
        self.assertEqual(self.s.git_head(), self.parent)

    def test_client_denied_after_death_before_settlement(self):
        token = self.writer()
        with patch("watchdog_git_fixture._settle_ref", side_effect=lambda *_: os._exit(75)):
            proc = multiprocessing.get_context("fork").Process(
                target=self.s.publish, args=(self.rev(), self.op, token, self.child))
            proc.start()
            proc.join(10)
        self.assertEqual(proc.exitcode, 75)
        with self.assertRaises(subprocess.CalledProcessError):
            git(self.work, "push", self.s.bare, "HEAD:" + REF)
        self.assertEqual(self.s.git_head(), self.parent)
        with self.assertRaisesRegex(RecoveryError, "pending transition"):
            self.s.finish(self.rev())
