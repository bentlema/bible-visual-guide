"""Issue 21 characterization of v1, including known takeover failures.

All remotes are temporary local bare repositories. The only provider is a mock.
"""
from concurrent.futures import ThreadPoolExecutor
import json
from pathlib import Path
import subprocess
from threading import Barrier
import unittest
from unittest.mock import Mock

import test_portrait_queue as fixture

adapter = fixture.module
WORKER = "000005"
PERSON = "exercise"
ROOT = Path(__file__).resolve().parents[1]


def git(root, *args, check=True):
    return subprocess.run(["git", "-C", str(root), "-c", "user.name=fixture",
                           "-c", "user.email=test@example.invalid", *args],
                          capture_output=True, text=True, check=check)


class DeliveryTests(unittest.TestCase):
    def setUp(self):
        f = fixture.PortraitQueueTests()
        self.addCleanup(f.doCleanups)
        f.setUp()
        self.f = f
        f.row["person_id"] = PERSON
        f.put(adapter.MANIFEST, f.manifest)
        f.review["manifest"] = f.ledger.pin(adapter.MANIFEST)
        f.put(adapter.REVIEW, f.review)
        f.ledger.prepare()
        state = json.loads(f.ledger.file(adapter.LEDGER).read_text())
        historical = json.loads((ROOT / adapter.LEDGER).read_text())
        self.history = historical["assignments"]
        self.archive = historical["retired_zero_call_assignments"]
        state.update(assignments=self.history, retired_zero_call_assignments=self.archive)
        f.put(adapter.LEDGER, state)
        self.old = self.history["lamech-son-of-methusael"]
        # Only the review/manifest pins are synthetic. Keep all historical rows intact.
        self.assignment = f.ledger.assign(PERSON, WORKER)["id"]
        f.put(".gitignore", b".production.lock\n")
        git(f.root, "add", ".")
        git(f.root, "commit", "-qm", "Fixture source")
        git(f.root, "branch", "-M", "main")
        remote = f.tmp / "bentlema/bible-visual-guide.git"
        remote.parent.mkdir()
        git(f.root, "clone", "--bare", str(f.root), str(remote))
        self.actors = []
        for name in ("origin", "duplicate"):
            root = f.tmp / name
            git(f.tmp, "clone", str(remote), str(root))
            stage = f.tmp / (name + "-stage")
            stage.mkdir()
            cap = stage / "cap.json"
            cap.write_text(json.dumps({**f.evidence, "task_id": adapter.WORKERS[WORKER],
                                       "scratch_directory": str(stage)}))
            self.actors.append((adapter.PortraitQueue(root, now=f.ledger.now), cap))
        self.provider = Mock(return_value=fixture.png())

    def op(self, actor, action, *, assignment=None, run=None, cap=None, **kwargs):
        queue, private = self.actors[actor]
        return queue.operate(action, PERSON, WORKER, assignment or self.assignment,
                             run or self.f.run_id, cap or private, **kwargs)

    def commit(self, actor):
        root = self.actors[actor][0].root
        git(root, "add", "production/portraits")
        git(root, "commit", "-qm", f"Fixture transition by actor {actor}")

    def sync(self, actor):
        root = self.actors[actor][0].root
        git(root, "pull", "--ff-only", "origin", "main")

    def publish(self, actor, action, **kwargs):
        result = self.op(actor, action, **kwargs)
        self.commit(actor)
        git(self.actors[actor][0].root, "push", "origin", "HEAD:main")
        self.sync(1 - actor)
        return result

    def send(self, actor, dispatch, **kwargs):
        proof = self.op(actor, "verify-dispatch", dispatch=dispatch, **kwargs)
        self.assertTrue(proof["publication_verified"])
        self.assertEqual(proof["dispatch_id"], dispatch)
        return self.provider(actor, dispatch)

    def history_intact(self, actor):
        state = json.loads(self.actors[actor][0].file(adapter.LEDGER).read_text())
        del state["assignments"][PERSON]
        self.assertEqual(state["assignments"], self.history)
        self.assertEqual(state["retired_zero_call_assignments"], self.archive)

    def test_delayed_old_delivery_and_mutable_readback(self):
        cap = self.actors[1][1]
        data = json.loads(cap.read_text())
        cap.write_text(json.dumps({**data, "scheduler_run": self.old["run"]}))
        with self.assertRaisesRegex(adapter.q.QueueError, "assignment does not match"):
            self.op(1, "claim", assignment=self.old["id"], run=self.old["run"])
        with self.assertRaisesRegex(adapter.q.QueueError, "already used"):
            self.op(1, "claim", run=self.old["run"])
        with self.assertRaisesRegex(adapter.q.QueueError, "another task or occurrence"):
            self.op(1, "claim")
        cap.write_text(json.dumps(data))
        # Counterexample: the same delayed actor adopts both current inputs.
        self.op(1, "claim")
        self.commit(1)
        git(self.actors[1][0].root, "push", "origin", "HEAD:main")
        with self.assertRaisesRegex(adapter.q.QueueError, "not the live published main"):
            self.op(0, "claim")
        self.history_intact(1)
        self.provider.assert_not_called()

    def race(self, action):
        # Both operations finish on the same base before either push starts.
        # Divergent commits race real non-force receive-pack on a local remote.
        before_push = Barrier(2)
        def contend(actor):
            self.op(actor, action)
            self.commit(actor)
            before_push.wait(timeout=10)
            return git(self.actors[actor][0].root, "push", "origin", "HEAD:main",
                       check=False).returncode
        with ThreadPoolExecutor(max_workers=2) as pool:
            results = list(pool.map(contend, (0, 1)))
        self.assertEqual(results.count(0), 1)
        loser = results.index(next(code for code in results if code))
        with self.assertRaisesRegex(adapter.q.QueueError, "not the live published main"):
            self.op(loser, action)
        self.history_intact(1 - loser)
        self.provider.assert_not_called()

    def test_race_before_claim(self):
        self.race("claim")

    def test_race_after_claim(self):
        self.publish(0, "claim")
        self.race("begin")

    def test_race_after_reservation(self):
        self.publish(0, "claim")
        self.publish(0, "begin")
        self.race("authorize")

    def test_takeover_after_claim(self):
        self.publish(0, "claim")
        self.publish(1, "begin")
        dispatch = self.publish(1, "authorize")["dispatch"]
        self.send(1, dispatch)
        self.provider.assert_called_once_with(1, dispatch)
        self.history_intact(1)

    def test_takeover_after_reservation(self):
        self.publish(0, "claim")
        self.publish(0, "begin")
        dispatch = self.publish(1, "authorize")["dispatch"]
        self.send(1, dispatch)
        self.provider.assert_called_once_with(1, dispatch)
        self.history_intact(1)

    def authorize(self):
        for action in ("claim", "begin", "authorize"):
            row = self.publish(0, action)
        return row["dispatch"]

    def test_after_authorization_and_consumption(self):
        dispatch = self.authorize()
        with self.assertRaisesRegex(adapter.q.QueueError, "invocation proof"):
            self.send(1, dispatch)
        data = self.send(0, dispatch)
        for actor in (0, 1):
            with self.assertRaisesRegex(adapter.q.QueueError, "invocation proof"):
                self.send(actor, dispatch)
        source = self.actors[0][1].parent / "fake-original"
        source.write_bytes(data)
        with self.assertRaisesRegex(adapter.q.QueueError, "matching live dispatch"):
            self.op(0, "record", dispatch=self.old["dispatch"], original=source)
        with self.assertRaisesRegex(adapter.q.QueueError, "consumed dispatch proof"):
            self.op(1, "record", dispatch=dispatch, original=source)
        self.publish(0, "record", dispatch=dispatch, original=source)
        with self.assertRaisesRegex(adapter.q.QueueError, "matching live dispatch"):
            self.op(0, "record", dispatch=dispatch, original=source)
        self.history_intact(0)
        self.provider.assert_called_once_with(0, dispatch)

    def test_ambiguous_provider_and_shared_staging(self):
        dispatch = self.authorize()
        # Counterexample if another process can read the origin's staging path.
        cap = self.actors[1][1]
        evidence = json.loads(cap.read_text())
        evidence["scratch_directory"] = str(self.actors[0][1].parent)
        cap.write_text(json.dumps(evidence))
        self.provider.side_effect = TimeoutError("simulated missing response")
        with self.assertRaises(TimeoutError):
            self.send(1, dispatch)
        for actor in (0, 1):
            with self.assertRaisesRegex(adapter.q.QueueError, "invocation proof"):
                self.send(actor, dispatch)
        self.provider.assert_called_once_with(1, dispatch)
        self.history_intact(0)

    def test_contended_proof_before_and_after_consumption(self):
        dispatch = self.authorize()
        # Both actors deliberately have access to the SAME proof location.
        # This stresses atomic consumption even if private staging fails.
        def race_send():
            ready = Barrier(2)
            def contend(actor):
                ready.wait(timeout=10)
                try:
                    self.send(actor, dispatch, cap=self.actors[0][1])
                except (adapter.q.QueueError, FileNotFoundError, FileExistsError):
                    return False
                return True
            with ThreadPoolExecutor(max_workers=2) as pool:
                return list(pool.map(contend, (0, 1)))
        self.assertEqual(race_send().count(True), 1)
        self.assertEqual(race_send().count(True), 0)
        self.assertEqual(self.provider.call_count, 1)
        self.history_intact(0)

    def test_interruption_between_consumption_and_call(self):
        dispatch = self.authorize()
        self.op(0, "verify-dispatch", dispatch=dispatch)
        for actor in (0, 1):
            with self.assertRaisesRegex(adapter.q.QueueError, "invocation proof"):
                self.send(actor, dispatch)
        self.provider.assert_not_called()
        self.history_intact(0)
