"""Disposable Git transactions. No network, provider access or production writes."""
from contextlib import contextmanager
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import validate_portrait_push as check
from portrait_queue import BASE, LEDGER, MANIFEST, PortraitQueue, q


class TransactionTests(unittest.TestCase):
    def git(self, *args):
        return subprocess.check_output(["git", "-C", self.root, *args], text=True).strip()

    def put(self, path, value):
        q.atomic_json(self.root / path, value)
        return self.queue.pin(path)

    def commit(self, message):
        self.put(LEDGER, self.state)
        self.git("add", ".")
        self.git("commit", "-q", "-m", message)
        return self.git("rev-parse", "HEAD")

    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.git("init", "-q")
        self.git("config", "user.name", "Fixture")
        self.git("config", "user.email", "fixture@example.invalid")
        self.queue = PortraitQueue(self.root)
        self.prompt = self.root / BASE / "prompts/first.txt"
        self.prompt.parent.mkdir(parents=True)
        self.prompt.write_text("Exact prompt.")
        entry = dict(reason="missing-first-candidate", profile={}, profile_record_sha256="fixture",
                     prompt=self.queue.pin(self.prompt))
        self.state = {"assignments": {"other": {"state": "saved", "attempt": "1" * 32}}}

        @contextmanager
        def transition(unused):
            yield self.state, {"first": entry}, None

        mock = patch.object(PortraitQueue, "transition", transition)
        mock.start()
        self.addCleanup(mock.stop)
        for script in check.BATCH_DEPENDENCIES:
            self.put(script, {})
        path = BASE / "incidents/batches/trial"
        source = self.put(path / "source.json", dict(kind=check.BATCH_SCOPE, batch_id="trial",
            service_limit_reached=False, holds={"A":"held","B":"held","C":"paused","watchdog":"paused"},
            people=["first"], max_calls=1, ledger=self.put(LEDGER, self.state), manifest=self.put(MANIFEST, {}),
            author="bentlema", source_url="https://example.invalid", session="session",
            implementation=[self.queue.pin(p) for p in check.BATCH_DEPENDENCIES],
            observed_at="2026-12-13T12:00:00Z", expires_at="2026-12-13T13:00:00Z"))
        review = self.put(path / "review.json", dict(scope=check.BATCH_SCOPE, decision="verified",
            source=source, reviewer="reviewer", review_url="https://example.invalid"))
        admission = self.put(path / "admission.json", dict(source_record=source, review_record=review))
        self.start = self.commit("fixture")
        self.row = dict(id="a"*32, attempt="b"*32, dispatch="c"*32, worker="foreground", session="session",
            authorized_at="2026-12-13T12:01:00Z", assigned_from=self.start, state="dispatched",
            execution_kind="independent-portrait-batch", admission=admission,
            profile={}, profile_record_sha256="fixture", prompt=entry["prompt"])
        self.state["assignments"]["first"] = self.row

    def charge(self):
        self.charged = self.commit(check.CHARGE + "first")
        check.validate(self.root, self.start, self.charged)

    def save(self, prompt="Exact prompt.", invalid=False):
        self.charge()
        path = self.root / BASE / "originals/first.png"
        path.parent.mkdir()
        Image.new("RGB", (3, 4)).save(path)
        self.row.update(dispatch_head=self.charged, owner_review="pending", state="saved",
                        image=q.image_info(path), saved_at="2026-12-13T12:01:30Z")
        if invalid:
            path.write_bytes(b"bad")
        self.row["original"] = self.queue.pin(path)
        self.row["receipt"] = self.put(BASE / "receipts" / ("first-" + "b"*32 + ".json"),
            dict(self.row, person_id="first", parameters=dict(prompt=prompt, transparent_background=False),
                 submitted_at="2026-12-13T12:01:03Z", returned_at="2026-12-13T12:01:22Z",
                 provider_usage="unavailable", origin_url="https://github.com/bentlema/bible-visual-guide/commit/" + self.charged))
        head = self.commit(check.SAVE + "first")
        check.validate(self.root, self.charged, head)

    def test_valid_save_and_wrong_parent(self):
        self.save()
        with self.assertRaises(ValueError):
            check.validate(self.root, self.start, self.git("rev-parse", "HEAD"))

    def test_wrong_prompt(self):
        with self.assertRaisesRegex(q.QueueError, "Receipt differs"):
            self.save(prompt="Different prompt.")

    def test_invalid_image_even_with_matching_digest(self):
        with self.assertRaises(q.QueueError):
            self.save(invalid=True)

    def test_unrelated_file(self):
        self.put("unrelated.json", {})
        with self.assertRaisesRegex(ValueError, "changed paths"):
            self.charge()

    def test_overwritten_history(self):
        self.state["assignments"]["other"]["state"] = "dispatched"
        with self.assertRaisesRegex(ValueError, "ledger mutation"):
            self.charge()

    def test_duplicate_attempt(self):
        self.row["attempt"] = "1"*32
        with self.assertRaisesRegex(q.QueueError, "reused attempt"):
            self.charge()

    def test_expired_or_reused_admission(self):
        self.row["authorized_at"] = "2026-12-13T13:00:00Z"
        with self.assertRaisesRegex(q.QueueError, "outside admission"):
            self.charge()
