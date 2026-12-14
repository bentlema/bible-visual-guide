import copy
from contextlib import contextmanager
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import jacob_trial as trial


class Queue:
    def __init__(self):
        self.rows = {"tubalcain": {"state": "dispatched"}, "bilhah": {"state": "saved"}}
        self.head = "main"
        self.root = Path(".")
        self.people = {person: {"profile": {}, "profile_record_sha256": person,
                                "prompt": {"path": person + ".txt"}} for person in trial.PEOPLE}

    @contextmanager
    def transition(self):
        yield {"assignments": copy.deepcopy(self.rows)}, self.people, self.head

    def save(self, ledger):
        self.rows = copy.deepcopy(ledger["assignments"])

    def now(self):
        return "2026-12-13T22:00:00Z"

    def pin(self, path):
        return {"path": str(path)}

    def publication(self, root, repo):
        return self.head


class TrialTests(unittest.TestCase):
    def setUp(self):
        self.queue = Queue()
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.stage = Path(self.temp.name)
        (self.stage / "return.png").write_bytes(b"test")
        self.calls = []
        self.commits = []
        self.fail_on = None

        def replace(target, value):
            mock = patch.object(target[0], target[1], value)
            mock.start()
            self.addCleanup(mock.stop)

        replace((trial, "admission"), lambda *args: {"provider_remaining_calls": "unknown", "holds": {}})
        replace((trial, "fresh"), lambda *args: None)
        replace((trial, "check_capacity"), lambda *args: None)
        replace((trial.q, "text_only_preflight"), lambda *args: None)
        replace((trial.q, "strict_json"), lambda *args: {
            "provider_remaining_calls": "unknown", "scratch_directory": self.temp.name, "parameters": {}})
        replace((trial, "publish"), self.publish)
        replace((trial, "push_ci"), lambda *args: None)
        replace((trial, "preserve"), self.preserve)

    def publish(self, queue, base, paths, message, exchange):
        self.assertEqual(base, queue.head)
        queue.head = str(len(self.commits) + 1)
        self.commits.append(copy.deepcopy(queue.rows))
        return queue.head

    def preserve(self, queue, path, person, row, parameters, reply):
        row.update(state="saved", owner_review="pending")
        return []

    def exchange(self, request):
        if request["action"] == "check-live":
            return {"dispatch": request["dispatch"], "holds": {}, "service_limit_reached": False}
        self.calls.append(request["person_id"])
        if request["person_id"] == self.fail_on:
            raise EOFError("uncertain result")
        return {"dispatch": request["dispatch"], "original": str(self.stage / "return.png"),
                "outcome": "original-returned", "origin_url": "https://example.invalid/trace"}

    def execute(self):
        return trial.run(self.queue, self.queue.head, "test", b"secret", self.stage, self.exchange)

    def test_one_versioned_correction_preserves_v1_and_blocks_replay(self):
        self.queue.rows.update(simeon={"attempt": "s1", "state": "saved"},
                               reuben={"attempt": "r1", "state": "saved"})
        before = copy.deepcopy(self.queue.rows)
        with patch.object(trial, "correction_entry", return_value=self.queue.people["simeon"]):
            def correct():
                return trial.run(self.queue, self.queue.head, "test", b"secret", self.stage,
                                 self.exchange, correction=True)
            self.assertEqual(correct(), "2")
            with self.assertRaises(trial.q.QueueError):
                correct()
        self.assertEqual(self.calls, ["simeon-v2"])
        self.assertEqual(self.queue.rows.pop("simeon-v2")["prior_attempt"], "s1")
        self.assertEqual(self.queue.rows, before)

    def test_three_distinct_charges_each_saved_before_next(self):
        self.assertEqual(self.execute(), "6")
        self.assertEqual(self.calls, list(trial.PEOPLE))
        for index, person in enumerate(trial.PEOPLE):
            self.assertEqual(self.commits[2 * index][person]["state"], "dispatched")
            self.assertEqual(self.commits[2 * index + 1][person]["state"], "saved")
        self.assertEqual(len({self.queue.rows[p]["attempt"] for p in trial.PEOPLE}), 3)
        self.assertEqual(self.queue.rows["tubalcain"], {"state": "dispatched"})
        self.assertEqual(self.queue.rows["bilhah"], {"state": "saved"})

    def test_uncertain_second_call_and_restart(self):
        self.fail_on = "reuben"
        with self.assertRaises(EOFError):
            self.execute()
        self.assertEqual(self.queue.rows["zilpah"]["state"], "saved")
        self.assertEqual(self.queue.rows["reuben"]["state"], "dispatched")
        self.assertNotIn("simeon", self.queue.rows)
        with self.assertRaises(trial.q.QueueError):
            self.execute()
        self.assertEqual(self.calls, ["zilpah", "reuben"])

    def test_failure_before_charge_ci_cannot_relay_native_call(self):
        with patch.object(trial, "push_ci", side_effect=RuntimeError("failed CI")):
            with self.assertRaises(RuntimeError):
                self.execute()
        self.assertEqual(self.calls, [])
        self.assertEqual(self.queue.rows["zilpah"]["state"], "dispatched")

    def test_save_ci_failure_stops_after_first_return(self):
        with patch.object(trial, "push_ci", side_effect=[None, RuntimeError("failed CI")]):
            with self.assertRaises(RuntimeError):
                self.execute()
        self.assertEqual(self.calls, ["zilpah"])
        self.assertEqual(self.queue.rows["zilpah"]["state"], "saved")
        self.assertNotIn("reuben", self.queue.rows)
