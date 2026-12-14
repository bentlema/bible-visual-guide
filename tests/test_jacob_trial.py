import copy
from contextlib import contextmanager
import hashlib
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import jacob_trial as trial
from portrait_batch import select_people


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

    def file(self, path):
        return self.root / path

    def publication(self, root, repo):
        return self.head


class TrialTests(unittest.TestCase):
    def setUp(self):
        self.queue = Queue()
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.stage = Path(self.temp.name)
        self.queue.root = self.stage / "queue"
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

    def batch(self, people=("levi", "judah", "dan"), name="next-001", max_calls=5):
        for person in people:
            self.queue.people[person] = {"reason": "missing-first-candidate", "profile": {},
                                         "profile_record_sha256": person, "prompt": {"path": person + ".txt"}}
        return trial.FirstPortraitBatch(trial.BATCH_ROOT / name / "admission.json", tuple(people), max_calls)

    def execute_batch(self, batch):
        return trial.run(self.queue, self.queue.head, "test", b"secret", self.stage, self.exchange, batch=batch)

    def test_pending_review_backlog_does_not_hold_other_people(self):
        batch = self.batch()
        self.queue.rows.update({f"pending-{i}": {"state": "saved", "owner_review": "pending"} for i in range(12)})
        self.queue.rows["revision"] = {"state": "saved", "owner_review": "revision-requested"}
        before = copy.deepcopy(self.queue.rows)
        self.assertEqual(self.execute_batch(batch), "6")
        self.assertEqual(self.calls, list(batch.people))
        for index, person in enumerate(batch.people):
            self.assertEqual(self.commits[2 * index][person]["state"], "dispatched")
            row = self.queue.rows.pop(person)
            self.assertEqual(row["owner_review"], "pending")
            self.assertEqual(row["execution_kind"], "independent-portrait-batch")
            self.assertEqual(row["admission"], {"path": str(batch.admission)})
        self.assertEqual(self.queue.rows, before)

    def test_first_candidate_mode_rejects_any_historical_attempt_and_reused_admission(self):
        batch = self.batch()
        for state in ("assigned", "dispatched", "spent-no-original", "saved"):
            self.queue.rows["levi"] = {"state": state, "owner_review": "accepted"}
            with self.subTest(state=state), self.assertRaises(trial.q.QueueError):
                self.execute_batch(batch)
        self.queue.rows.pop("levi")
        self.queue.rows["levi-v2"] = {"person_id": "levi", "state": "saved"}
        with self.assertRaises(trial.q.QueueError):
            self.execute_batch(batch)
        self.queue.rows.pop("levi-v2")
        self.queue.rows["earlier"] = {"state": "saved", "admission": {"path": str(batch.admission)}}
        with self.assertRaisesRegex(trial.q.QueueError, "already consumed"):
            self.execute_batch(batch)
        self.assertEqual(self.calls, [])

    def test_batch_failure_preserves_prefix_and_allows_new_independent_admission(self):
        batch = self.batch()
        self.fail_on = "judah"
        with self.assertRaises(EOFError):
            self.execute_batch(batch)
        self.assertEqual(self.queue.rows["levi"]["state"], "saved")
        self.assertEqual(self.queue.rows["judah"]["state"], "dispatched")
        self.assertNotIn("dan", self.queue.rows)
        with self.assertRaises(trial.q.QueueError):
            self.execute_batch(batch)
        self.execute_batch(self.batch(("dan",), name="next-002"))
        self.assertEqual(self.calls, ["levi", "judah", "dan"])
        self.assertEqual(self.queue.rows["judah"]["state"], "dispatched")

    def test_orphan_original_is_excluded_before_any_new_charge_or_call(self):
        batch = self.batch()
        original = self.queue.file(trial.BASE / "originals/levi.png")
        original.parent.mkdir(parents=True)
        original.write_bytes(b"existing original awaits recovery")
        before = copy.deepcopy(self.queue.rows)
        existing = trial.existing_original_ids(self.queue)
        people = {person: self.queue.people[person] for person in batch.people}
        self.assertEqual(select_people(people, self.queue.rows, existing=existing), ["judah", "dan"])
        with self.assertRaises(trial.q.QueueError):
            self.execute_batch(batch)
        self.assertEqual(self.calls, [])
        self.assertEqual(self.commits, [])
        self.assertEqual(self.queue.rows, before)


class BatchScopeTests(unittest.TestCase):
    def setUp(self):
        self.path = trial.BATCH_ROOT / "next-001" / "admission.json"

    def test_selector_skips_existing_identities_and_keeps_finite_order(self):
        people = {person: {"reason": "missing-first-candidate"} for person in
                  ("pending", "accepted", "uncertain", "assigned", "versioned", "levi", "judah", "dan")}
        rows = {"pending": {"state": "saved", "owner_review": "pending"},
                "accepted": {"state": "saved", "owner_review": "accepted"},
                "uncertain": {"state": "dispatched"}, "assigned": {"state": "assigned"},
                "versioned-v2": {"state": "saved", "person_id": "versioned"}}
        self.assertEqual(select_people(people, rows, 2, ["uncertain", "judah", "judah"]), ["judah", "levi"])
        self.assertEqual(select_people(people, rows), ["levi", "judah", "dan"])
        with self.assertRaises(trial.q.QueueError):
            select_people(people, rows, preferred=["outside"])

    def test_batch_limits_duplicate_ids_and_historical_paths(self):
        for maximum, people in ((0, ("levi",)), (11, ("levi",)), (True, ("levi",)),
                                (1, ("levi", "judah")), (5, ("levi", "levi")), (5, ())):
            with self.subTest(maximum=maximum, people=people), self.assertRaises(trial.q.QueueError):
                trial.FirstPortraitBatch(self.path, people, maximum)
        for path in (trial.ADMISSION, trial.CORRECTION, Path("/outside/admission.json")):
            with self.subTest(path=path), self.assertRaises(trial.q.QueueError):
                trial.FirstPortraitBatch(path, ("levi",))
        self.assertEqual(trial.FirstPortraitBatch(self.path, tuple(f"person-{i}" for i in range(10)), 10).max_calls, 10)

    def test_review_binds_exact_batch_list_limit_session_and_implementation(self):
        queue = Queue()
        secret = b"x" * 32
        batch = trial.FirstPortraitBatch(self.path, ("levi", "judah"), 5)
        source_pin = {"path": "source"}
        source = {"kind": trial.BATCH_SCOPE, "author": "bentlema", "source_url": "https://example.invalid/source",
                  "batch_id": "next-001", "people": list(batch.people), "max_calls": 5,
                  "session": "receiver", "claimant_sha256": hashlib.sha256(secret).hexdigest(),
                  "ledger": queue.pin(trial.LEDGER), "manifest": queue.pin(trial.MANIFEST),
                  "implementation": [queue.pin(path) for path in trial.BATCH_DEPENDENCIES],
                  "holds": {"A": "held", "B": "held", "C": "paused", "watchdog": "paused"}}
        review = {"scope": trial.BATCH_SCOPE, "source": source_pin, "decision": "verified",
                  "reviewer": "independent", "review_url": "https://example.invalid/review"}
        with patch.object(trial, "admission_records", return_value=(source, review, source_pin)):
            self.assertEqual(trial.admission(queue, "receiver", secret, batch=batch), source)
        for change in ({"people": ["judah", "levi"]}, {"max_calls": 10}, {"batch_id": "different"},
                       {"session": "other"}, {"implementation": []}, {"ledger": {}}):
            with self.subTest(change=change), patch.object(trial, "admission_records",
                    return_value=({**source, **change}, review, source_pin)), self.assertRaises(trial.q.QueueError):
                trial.admission(queue, "receiver", secret, batch=batch)
