"""Exercise independent release, simultaneous return handling and interruption in local Git."""
from contextlib import contextmanager
import copy
import hashlib
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import portrait_wave as wave
import validate_portrait_push as check
from portrait_queue import BASE, LEDGER, MANIFEST, PortraitQueue, q

NOW = "2026-12-14T17:00:00Z"


class WaveTest(unittest.TestCase):
    def git(self, *args):
        return subprocess.check_output(["git", "-C", self.root, *args], text=True).strip()

    def commit(self, msg):
        self.git("add", ".")
        self.git("commit", "-qm", msg)
        return self.git("rev-parse", "HEAD")

    def write(self, path, val):
        q.atomic_json(self.root / path, val)
        return self.queue.pin(path)

    def prepare(self, width=2):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.stage = Path(tmp.name)
        self.root = self.stage / "repo"
        self.root.mkdir()
        (self.root / BASE / "originals").mkdir(parents=True)
        self.git("init", "-q")
        self.git("config", "user.name", "Fixture")
        self.git("config", "user.email", "fixture@example.invalid")
        self.queue = PortraitQueue(self.root, now=lambda: NOW)
        self.people, self.caps, self.roster, self.keys = {}, {}, [], {}
        for script in wave.FILES:
            self.write(script, {})
        for i in range(width):
            key = bytes([i])*32
            names = [f"person-{i}-{j}" for j in range(10 // width)]
            self.roster.append(dict(batch_id=f"trial-{i}", session=f"session-{i}", execution=f"worker-{i}",
                                    claimant_sha256=hashlib.sha256(key).hexdigest(), people=names))
            for name in names:
                self.keys[name] = key
                prompt = BASE / "prompts" / (name + ".txt")
                (self.root / prompt).parent.mkdir(parents=True, exist_ok=True)
                (self.root / prompt).write_text(name + ".")
                self.people[name] = dict(prompt=self.queue.pin(prompt), profile={}, profile_record_sha256="test",
                                         reason="missing-first-candidate")
                self.caps[name] = self.stage / (name + ".json")
                q.atomic_json(self.caps[name], dict(access="available", tool="image_gen__imagegen",
                    original_access="data_url", scratch_directory=str(self.stage), provider_remaining_calls="unknown",
                    service_limit_reached=False, parameters=dict(prompt=name+".", transparent_background=False)))
        initial = self.write(LEDGER, {"assignments": {"old": {"state": "dispatched"}}})
        manifest = self.write(MANIFEST, {})
        for slot in self.roster:
            path = BASE / "incidents/batches" / slot["batch_id"]
            source = self.write(path / "source.json", dict(slot, author="bentlema", kind=wave.BATCH_SCOPE,
                staging_sha256=hashlib.sha256(str(self.stage.resolve()).encode()).hexdigest(),
                ledger=initial, manifest=manifest, source_url="https://example.invalid", holds=wave.HOLDS,
                implementation=[self.queue.pin(p) for p in wave.BATCH_DEPENDENCIES],
                parallel_implementation=[self.queue.pin(p) for p in wave.FILES], parallel=self.roster,
                max_calls=len(slot["people"]), observed_at=NOW, expires_at="2026-12-14T17:59:59Z",
                provider_remaining_calls="unknown", service_limit_reached=False))
            review = self.write(path / "review.json", dict(source=source, scope=wave.BATCH_SCOPE, reviewer="reviewer",
                review_url="https://example.invalid", decision="verified"))
            self.write(path / "admission.json", dict(source_record=source, review_record=review))
        self.head = self.commit("admission")

        @contextmanager
        def transition(queue):
            yield q.strict_json(self.root / LEDGER), self.people, self.git("rev-parse", "HEAD")

        mock = patch.object(PortraitQueue, "transition", transition)
        mock.start()
        self.addCleanup(mock.stop)

    def charge(self):
        self.names = wave.charge(self.queue, self.head, self.roster, wave.HOLDS, self.caps)
        head = self.commit(wave.CHARGE + " ".join(self.names))
        check.validate(self.root, self.head, head)
        self.head = head
        self.rows = q.strict_json(self.root / LEDGER)["assignments"]

    def release(self, n, key=None):
        name = self.names[n]
        return wave.release(self.queue, self.head, name, self.roster[n]["execution"], self.rows[name]["dispatch"],
                            self.keys[name] if key is None else key, self.caps[name], wave.HOLDS, self.stage)

    def settle(self, count):
        replies = {}
        for n in reversed(range(count)):
            name = self.names[n]
            self.release(n)
            path = self.stage / (name+".png")
            Image.new("RGB", (4, 5), (int(name.split("-")[1]), int(name[-1]), 1)).save(path)
            replies[name] = dict(charge=self.head, dispatch=self.rows[name]["dispatch"], outcome="original-returned",
                original=str(path), bytes=path.stat().st_size, sha256=hashlib.sha256(path.read_bytes()).hexdigest(),
                origin_url="https://github.com/bentlema/bible-visual-guide/commit/"+self.head, submitted_at=NOW,
                returned_at=NOW, execution=self.roster[n]["execution"])
        wave.save(self.queue, self.head, self.names, replies)
        head = self.commit(wave.SAVE + " ".join(replies))
        check.validate(self.root, self.head, head)
        self.head = head

    def test_two_by_five_reverse_returns(self):
        self.prepare()
        for n in range(5):
            self.charge()
            self.settle(2)
        with self.assertRaises(q.QueueError):
            self.charge()

    def test_three_workers(self):
        self.prepare(3)
        self.charge()
        self.settle(3)

    def test_partial_save_keeps_sibling_charged_and_stops(self):
        self.prepare()
        self.charge()
        self.settle(1)
        with self.assertRaises(q.QueueError):
            self.charge()
        rows = q.strict_json(self.root / LEDGER)["assignments"]
        self.assertEqual([rows[n]["state"] for n in self.names], ["saved", "dispatched"])

    def test_stale_worker_and_repeated_take(self):
        self.prepare()
        self.charge()
        with self.assertRaises(q.QueueError):
            self.release(0, self.keys[self.names[1]])
        self.release(0)
        with self.assertRaises(FileExistsError):
            self.release(0)
        (self.stage / "halted").touch()
        with self.assertRaises(q.QueueError):
            self.release(1)

    def test_duplicate_person_or_worker_and_excess_count(self):
        self.prepare()
        for k in ("execution", "people", "session", "batch_id", "claimant_sha256"):
            bad = copy.deepcopy(self.roster)
            bad[1][k] = bad[0][k]
            with self.assertRaises(q.QueueError):
                wave.validate_roster(bad)
        for slot in self.roster:
            slot["people"].append(slot["batch_id"])
        with self.assertRaises(q.QueueError):
            wave.validate_roster(self.roster)
