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
        self.now = 1797058799
        self.cap = dict(total=1, daily=1, per_run=1, outside_total=0, outside_today=0, remaining=1)
        self.store = store.FixtureStore(self.bare, lambda: dict(self.cap, available=True, observed_at=self.now),
                                        lambda: self.now)
        self.token = store.fence.new_token()
        self.source = self.store.head()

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
        store.git(self.f.root, "push", self.bare, "HEAD:" + store.REF)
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
            store.fence.claim(state, 0, "000004", "historic", self.token, now=0, ttl=10, limit=1)
        state, p = store.fence.claim(state, 0, "000004", "fresh", self.token, now=0, ttl=10, limit=1)
        state = store.fence.advance(state, 1, p, self.token, "reserve", now=0)
        with self.assertRaisesRegex(store.fence.FenceError, "Dispatch reused"):
            store.fence.advance(state, 2, p, self.token, "authorize", now=0, dispatch="old")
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
        self.assertEqual(self.store.head(), self.source)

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
