"""Exercise the draft adapter only against temporary Git repositories."""
import concurrent.futures
import json
from pathlib import Path
import subprocess
import sys
import threading
import unittest
from unittest.mock import patch

import test_portrait_queue as fixture

with patch.object(sys, "path", [str(Path(__file__).resolve().parents[1] / "scripts"), *sys.path]):
    import portrait_fixture_store as store


class StoreTests(unittest.TestCase):
    def setUp(self):
        self.f = fixture.PortraitQueueTests()
        self.f.setUp()
        self.addCleanup(self.f.doCleanups)
        self.f.ledger.prepare()
        self.bare = self.f.tmp / "remote.git"
        store.git(self.f.root, "branch", "-M", "portrait-fixture")
        store.git(self.f.root, "add", ".")
        store.git(self.f.root, "-c", "user.name=Fixture", "-c", "user.email=f@example.invalid",
                  "commit", "-qm", "Reviewed fixture")
        store.git(self.f.tmp, "clone", "-q", "--bare", self.f.root, self.bare)
        self.hook = self.bare / "hooks/reference-transaction"
        self.hook.write_text(store.REF_HOOK)
        self.hook.chmod(0o755)
        self.now = 1797058799
        self.cap = dict(total=1, daily=1, per_run=1, outside_total=0, outside_today=0, remaining=1)
        self.store = store.FixtureStore(self.bare, lambda: dict(self.cap, available=True, observed_at=self.now),
                                        lambda: self.now)
        self.token = store.fence.new_token()
        self.source = self.store.head()
        self.approve_fixture_history()

    def approve_fixture_history(self):
        pin = self.f.ledger.pin(store.LEDGER)["sha256"]
        override = patch.object(store, "REVIEWED_V1_SHA256", pin)
        override.start()
        self.addCleanup(override.stop)

    def push_fixture_source(self):
        proposed = store.git(self.f.root, "rev-parse", "HEAD")
        with store._permit_transition(self.bare, self.store.head(), proposed):
            store.git(self.f.root, "push", "-q", self.bare, "HEAD:" + store.REF)

    def state(self):
        return json.loads(store.git(self.bare, "show", self.store.head() + ":" + str(store.LEDGER)))

    def move(self, action, expected=None, **kw):
        return self.store.transition(expected or self.store.head(), action, "000004", self.f.run_id,
                                     self.token, person="seth", dispatch="dispatch", **kw)

    def test_migration_pins_and_single_authority(self):
        legacy = self.state()
        self.store.migrate(self.source)
        self.assertEqual(self.state()["legacy"], legacy)
        store.git(self.f.root, "fetch", self.bare, store.REF)
        store.git(self.f.root, "checkout", "-q", "--detach", "FETCH_HEAD")
        with self.assertRaises(fixture.q.QueueError):
            self.f.ledger.assign("seth", "000004")
        with self.assertRaises(store.fence.FenceError):
            self.store.migrate(self.source)

    def test_substituted_input(self):
        self.f.manifest["entries"][0]["person_id"] = "substitute"
        self.f.put(fixture.module.MANIFEST, self.f.manifest)
        store.git(self.f.root, "-c", "user.name=Fixture", "-c", "user.email=f@example.invalid",
                  "commit", "-qam", "Changed manifest")
        self.push_fixture_source()
        head = self.store.head()
        with self.assertRaises(store.fence.FenceError):
            self.store.migrate(head)
        self.assertEqual(head, self.store.head())

    def race(self, action):
        expected = self.store.head()
        barrier = threading.Barrier(2)
        original = store.git

        def sync(root, *args):
            if args[0] == "push":
                barrier.wait(timeout=10)
            return original(root, *args)

        with patch.object(store, "git", sync), concurrent.futures.ThreadPoolExecutor(2) as pool:
            futures = [pool.submit(self.move, action, expected) for _ in range(2)]
            errors = [f.exception() for f in futures]
            self.assertEqual(sum(e is None for e in errors), 1, errors)
            self.assertTrue(any(isinstance(e, subprocess.CalledProcessError) for e in errors))
        self.assertEqual(original(self.bare, "rev-parse", self.store.head() + "^"), expected)

    def test_races_and_atomic_verified_late_result(self):
        self.store.migrate(self.source)
        self.race("claim")
        self.move("reserve")
        self.race("authorize")
        self.race("consume")
        self.now += 301
        self.move("quarantine")
        head = self.store.head()
        path = self.f.tmp / "result"
        path.write_bytes(b"broken")
        with self.assertRaises(store.q.QueueError):
            self.move("record", original=path)
        self.assertEqual(self.store.head(), head)
        path.write_bytes(fixture.png(3))  # Identical to a published fixture.
        with self.assertRaises(store.fence.FenceError):
            self.move("record", original=path)
        path.write_bytes(fixture.png())
        self.move("record", original=path)
        row = self.state()["jobs"]["seth"]
        paths = store.git(self.bare, "diff", "--name-only", head, self.store.head()).splitlines()
        self.assertCountEqual(paths, [str(store.LEDGER), row["receipt"]["path"], row["original"]["path"]])
        receipt = json.loads(store.git(self.bare, "show", self.store.head() + ":" + row["receipt"]["path"]))
        self.assertEqual(receipt["parameters"], self.f.evidence["parameters"])
        with self.assertRaises(store.fence.FenceError):
            self.move("consume")

    def test_clock_and_capacity_rechecked_across_midnight(self):
        self.store.migrate(self.source)
        with self.assertRaises(store.fence.FenceError):
            self.move("claim", ttl=3601)
        self.move("claim")
        self.now -= 1
        with self.assertRaises(store.fence.FenceError):
            self.move("reserve")
        self.now += 1
        self.move("reserve")
        self.move("authorize")
        self.assertNotEqual(store.day(self.now), store.day(self.now + 1))
        self.now += 1
        for key in ("remaining", "total", "per_run", "daily"):
            with self.subTest(key=key), patch.dict(self.cap, {key: 0}), self.assertRaises(store.fence.FenceError):
                self.move("consume")
        self.move("consume")
        self.now += 300
        with self.assertRaises(store.fence.FenceError):
            self.move("consume")

    def test_lost_acknowledgement(self):
        self.store.migrate(self.source)
        self.move("claim")
        self.move("reserve")
        self.move("authorize")
        git = store.git

        def lost(root, *args):
            result = git(root, *args)
            if args[0] == "push":
                raise OSError("lost acknowledgement")
            return result

        with patch.object(store, "git", lost), self.assertRaises(OSError):
            self.move("consume")
        self.assertEqual(self.state()["jobs"]["seth"]["state"], "consumed")
        with self.assertRaises(store.fence.FenceError):
            self.move("consume")

    def test_expiry_between_publication_and_tool_entry(self):
        self.store.migrate(self.source)
        self.move("claim")
        self.move("reserve")
        self.move("authorize")
        with patch.object(self.store, "clock", side_effect=[self.now, self.now + 300]):
            with self.assertRaisesRegex(store.fence.FenceError, "expired before fixture entry"):
                self.store.consume_for_fixture(self.store.head(), "000004", self.f.run_id, self.token,
                                               "seth", "dispatch", lambda _: self.fail("expired entry"))
        self.assertEqual(self.state()["jobs"]["seth"]["state"], "consumed")

    def test_service_day_changes_between_consume_and_entry(self):
        self.store.migrate(self.source)
        self.move("claim")
        self.move("reserve")
        self.move("authorize")
        with patch.object(self.store, "clock", side_effect=[self.now, self.now + 1]):
            with self.assertRaisesRegex(store.fence.FenceError, "Service day changed"):
                self.store.consume_for_fixture(self.store.head(), "000004", self.f.run_id, self.token,
                                               "seth", "dispatch", lambda _: self.fail("cross-day entry"))
        self.assertEqual(self.state()["jobs"]["seth"]["state"], "consumed")

    def test_archived_ids_and_completed_charges(self):
        self.store.migrate(self.source)
        state = self.state()
        state["legacy"]["retired_zero_call_assignments"] = {
            "archived": {"person_id": "sarah", "assignment": {"run": "historic", "dispatch": "old"}}}
        with self.assertRaisesRegex(store.fence.FenceError, "Occurrence"):
            store.fence.claim(state, 0, "000004", "historic", self.token, now=self.now, ttl=10, limit=1)
        state, p = store.fence.claim(state, 0, "000004", "fresh", self.token, now=self.now, ttl=10, limit=1)
        state = store.fence.advance(state, 1, p, self.token, "reserve", now=self.now)
        with self.assertRaisesRegex(store.fence.FenceError, "Dispatch reused"):
            store.fence.advance(state, 2, p, self.token, "authorize", now=self.now, dispatch="old")
        state["jobs"][p].update(state="saved", charge_times=[self.now])
        for seconds, total, daily, allowed in [(0, 1, 2, False), (0, 2, 1, False), (1, 2, 1, True)]:
            now = self.now + seconds
            caps = dict(self.cap, total=total, daily=daily, available=True, observed_at=now)
            if allowed:
                store.check_capacity(state, now, caps)
            else:
                with self.assertRaises(store.fence.FenceError):
                    store.check_capacity(state, now, caps)

    def test_rewound_remote_rejects_stale_proposal(self):
        expected = self.store.migrate(self.source)
        git = store.git

        def rewind(root, *args):
            if args[0] == "push":
                git(self.bare, "update-ref", store.REF, self.source, expected)
            return git(root, *args)

        with patch.object(store, "git", rewind), self.assertRaises(subprocess.CalledProcessError):
            self.move("claim")
        self.assertEqual(self.store.head(), expected)

    def test_ambiguous_fixture_call_cannot_be_repeated(self):
        self.store.migrate(self.source)
        self.move("claim")
        self.move("reserve")
        self.move("authorize")
        calls = []

        def timeout(params):
            calls.append(params)
            raise TimeoutError

        def enter():
            self.store.consume_for_fixture(self.store.head(), "000004", self.f.run_id, self.token,
                                           "seth", "dispatch", timeout)
        with self.assertRaises(TimeoutError):
            enter()
        with self.assertRaises(store.fence.FenceError):
            enter()
        self.assertEqual(calls, [self.f.evidence["parameters"]])

    def test_previously_recorded_digest_missing_from_current_tree(self):
        source = self.f.tmp / "returned"
        data = fixture.png()
        source.write_bytes(data)
        state = {"legacy": {"assignments": {"older": {"original": {
            "sha256": store.hashlib.sha256(data).hexdigest()}}}}, "jobs": {}}
        with self.assertRaisesRegex(store.fence.FenceError, "Duplicate recorded original"):
            store.record(self.f.ledger, state, {}, "seth", self.token, "dispatch", source, self.now)

    def publish_source(self):
        store.git(self.f.root, "add", ".")
        store.git(self.f.root, "-c", "user.name=Fixture", "-c", "user.email=f@example.invalid",
                  "commit", "-qm", "Historical fixture")
        self.push_fixture_source()
        return self.store.head()

    def test_daily_one_across_occurrences_and_clock_rollback(self):
        path = "production/portraits/prompts/enos.txt"
        self.f.put(path, b"Paint Enos.")
        self.f.manifest["entries"].append(dict(self.f.row, person_id="enos", name="Enos",
                                               prompt=self.f.ledger.pin(path)))
        self.f.manifest["total"] = 2
        self.f.put(store.MANIFEST, self.f.manifest)
        self.f.review["manifest"] = self.f.ledger.pin(store.MANIFEST)
        self.f.put(store.REVIEW, self.f.review)
        legacy = self.state()
        legacy.update(manifest=self.f.ledger.pin(store.MANIFEST), review=self.f.ledger.pin(store.REVIEW))
        self.f.put(store.LEDGER, legacy)
        self.cap.update(total=2, remaining=2)
        self.approve_fixture_history()
        self.store.migrate(self.publish_source())
        self.now += 1  # Boise midnight
        for action in ("claim", "reserve", "authorize"):
            self.move(action)
        calls = []
        self.store.consume_for_fixture(self.store.head(), "000004", self.f.run_id, self.token,
                                       "seth", "dispatch", calls.append)
        source = self.f.tmp / "returned"
        source.write_bytes(fixture.png())
        self.move("record", original=source)
        head = self.store.head()
        for offset, error in [(-1, "regressing queue clock"), (0, "Insufficient capacity")]:
            with self.subTest(offset=offset), patch.object(self.store, "clock", return_value=self.now + offset):
                with patch.object(self.store, "capacity", return_value=dict(
                        self.cap, available=True, observed_at=self.now + offset)):
                    with self.assertRaisesRegex(store.fence.FenceError, error):
                        self.store.transition(head, "claim", "000005", self.f.review["scheduler_run"],
                                              store.fence.new_token())
            self.assertEqual(head, self.store.head())
        self.assertEqual(len(calls), 1)

    def test_blocking_dependency_at_entry(self):
        for dependency in ("capacity", "head"):
            for seconds in (1, 300):
                with self.subTest(dependency=dependency, seconds=seconds):
                    test = StoreTests()
                    self.addCleanup(test.doCleanups)
                    test.setUp()
                    test.store.migrate(test.source)
                    for action in ("claim", "reserve", "authorize"):
                        test.move(action)
                    expected = test.store.head()
                    original = getattr(test.store, dependency)
                    final_read = False
                    show = store.git

                    def observe(root, *args):
                        nonlocal final_read
                        result = show(root, *args)
                        if args[0] == "show":
                            final_read = True
                        return result

                    def delayed():
                        result = original()
                        if final_read:
                            test.now += seconds
                        return result

                    with patch.object(test.store, dependency, delayed), patch.object(store, "git", observe):
                        with self.assertRaises(store.fence.FenceError):
                            test.store.consume_for_fixture(expected, "000004", test.f.run_id, test.token,
                                                           "seth", "dispatch", lambda _: self.fail("late entry"))
                    self.assertEqual(test.state()["jobs"]["seth"]["state"], "consumed")

    def test_migration_requires_historical_receipt(self):
        self.f.assignment = self.f.ledger.assign("seth", "000004")["id"]
        self.f.op("claim")
        self.f.op("begin")
        dispatch = self.f.op("authorize")["dispatch"]
        self.f.op("verify-dispatch", dispatch=dispatch)
        original = self.f.tmp / "staged" / "result"
        original.write_bytes(fixture.png())
        row = self.f.op("record", dispatch=dispatch, original=original)
        self.approve_fixture_history()
        self.f.ledger.file(row["receipt"]["path"]).unlink()
        expected = self.publish_source()
        with self.assertRaises((OSError, store.q.QueueError)):
            self.store.migrate(expected)
        self.assertEqual(expected, self.store.head())

    def test_omitted_assignment_rejected_with_intact_artifacts(self):
        self.f.assignment = self.f.ledger.assign("seth", "000004")["id"]
        self.f.op("claim")
        self.f.op("begin")
        dispatch = self.f.op("authorize")["dispatch"]
        self.f.op("verify-dispatch", dispatch=dispatch)
        original = self.f.tmp / "staged" / "result"
        original.write_bytes(fixture.png())
        row = self.f.op("record", dispatch=dispatch, original=original)
        self.approve_fixture_history()
        legacy = store.q.strict_json(self.f.ledger.file(store.LEDGER))
        del legacy["assignments"]["seth"]
        self.f.put(store.LEDGER, legacy)
        head = self.publish_source()
        with self.assertRaisesRegex(store.fence.FenceError, "Unreviewed historical ledger"):
            self.store.migrate(head)
        self.assertEqual(self.store.head(), head)
        for key in ("original", "receipt"):
            self.assertEqual(self.f.ledger.pin(row[key]["path"]), row[key])

    def test_ref_protection_and_consumption_survive_replay(self):
        self.hook.chmod(0o644)
        with self.assertRaisesRegex(store.fence.FenceError, "forward-only"):
            self.store.migrate(self.source)
        self.hook.chmod(0o755)
        self.store.migrate(self.source)
        for action in ("claim", "reserve", "authorize"):
            self.move(action)
        auth = self.store.head()
        calls = []
        self.store.consume_for_fixture(auth, "000004", self.f.run_id, self.token, "seth", "dispatch", calls.append)
        spent = self.store.head()
        before = self.state()
        tree = store.git(self.bare, "rev-parse", auth + "^{tree}")
        successor = store.git(self.bare, "-c", "user.name=Fixture", "-c", "user.email=f@example.invalid",
                              "commit-tree", tree, "-p", spent, "-m", "Unauthorized replacement")
        for args in [(store.REF, successor, spent), (store.REF, auth, spent), ("-d", store.REF, spent),
                     ("refs/heads/unmanaged", spent)]:
            with self.assertRaises(subprocess.CalledProcessError):
                store.git(self.bare, "update-ref", *args)
        with self.assertRaises(store.fence.FenceError):
            self.store.consume_for_fixture(auth, "000004", self.f.run_id, self.token,
                                           "seth", "dispatch", calls.append)
        self.assertEqual(self.store.head(), spent)
        self.assertEqual(self.state(), before)
        self.assertEqual(len(calls), 1)


class HistoricalPreflightTests(unittest.TestCase):
    def test_repository_v1_evidence(self):
        queue = store.PortraitQueue(Path(__file__).resolve().parents[1])
        legacy = store.q.strict_json(queue.file(store.LEDGER))
        store.verify_history(queue, legacy, store.reviewed(queue, legacy))
