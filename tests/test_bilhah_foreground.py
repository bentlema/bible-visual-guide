"""Disposable Git remotes, mock service evidence and a synthetic one-pixel PNG."""
from concurrent.futures import ThreadPoolExecutor
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import threading
import unittest
from unittest.mock import patch

from test_queue import png

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import bilhah_foreground as fg
from portrait_queue import LEDGER, MANIFEST, REVIEW


def git(root, *args):
    return subprocess.check_output(["git", "-C", str(root), *args], text=True).strip()


class Foreground(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.tmp = Path(temp.name)
        self.root = self.tmp / "work"
        self.root.mkdir()
        self.remote = self.tmp / "bentlema/bible-visual-guide.git"
        self.remote.parent.mkdir()
        git(self.tmp, "init", "--bare", "-q", "-b", "main", str(self.remote))
        git(self.root, "init", "-q", "-b", "main")
        git(self.root, "remote", "add", "origin", str(self.remote))
        self.configure(self.root)
        manifest = json.loads((ROOT / MANIFEST).read_bytes())
        entry = next(row for row in manifest["entries"] if row["person_id"] == "bilhah")
        manifest.update(entries=[entry], total=1)
        pins = manifest["source_registry"] + [entry[k] for k in ("prompt", "profile")]
        for path in {p["path"] for p in pins} | {MANIFEST, LEDGER, REVIEW, fg.SCRIPT, "scripts/queue.py",
                                                  "scripts/portrait_queue.py", "production/queue.json"}:
            target = self.root / path
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(ROOT / path, target)
        # This disposable remote replays the pre-S3 publication of a synthetic PNG.
        (self.root / ".gitignore").write_text(".production.lock\n__pycache__/\n")
        self.queue = self.make_queue(self.root)
        fg.q.atomic_json(self.root / MANIFEST, manifest)
        review = fg.q.strict_json(self.root / REVIEW)
        review.update(manifest=self.queue.pin(MANIFEST), adapter=self.queue.pin("scripts/portrait_queue.py"),
                      queue_helpers=self.queue.pin("scripts/queue.py"))
        fg.q.atomic_json(self.root / REVIEW, review)
        fg.q.atomic_json(self.root / LEDGER, dict(schema_version=1, manifest=self.queue.pin(MANIFEST),
                         review=self.queue.pin(REVIEW), retired_zero_call_assignments={"fixture": {}},
                         assignments={"tubalcain": {"state": "dispatched", "worker": "000004"},
                                      "lamech": {"state": "saved", "worker": "000005"}}))
        fg.q.atomic_json(self.root / "production/queue.json", {"control": {"enabled": False}})
        self.secret = bytes(range(32))
        self.session = "disposable-session"
        self.cap = self.tmp / "cap.json"
        prompt = (self.root / fg.BASE / "prompts/bilhah-v1.txt").read_text()
        self.cap.write_text(json.dumps(dict(access="available", tool="image_gen__imagegen", original_access="data_url",
            service_limit_reached=False, provider_remaining_calls=2, scratch_directory=str(self.tmp),
            parameters=dict(prompt=prompt, transparent_background=False))))
        self.permit = dict(decision="one-bilhah-first-attempt", ledger=self.queue.pin(LEDGER),
            adapter=self.queue.pin(fg.SCRIPT), claimant_sha256=fg.sha(self.secret), standby_task=fg.C_TASK,
            standby_status="paused", observed_at="2026-12-13T16:44:00Z", expires_at="2026-12-13T16:50:00Z",
            provider_remaining_calls=2)
        self.envelope(fg.ADMISSION, "native-foreground-admission", self.permit)
        self.base = self.publish()
        self.before = fg.q.strict_json(self.root / LEDGER)

    def configure(self, root):
        git(root, "config", "user.name", "Fixture")
        git(root, "config", "user.email", "fixture@example.invalid")

    def make_queue(self, root):
        return fg.PortraitQueue(root, now=lambda: "2026-12-13T16:45:00Z")

    def envelope(self, path, kind, fields):
        source = path.with_suffix(".source.json")
        review = path.with_suffix(".review.json")
        fg.q.atomic_json(self.root / source, dict(kind=kind, author="bentlema", session=self.session,
                         source_url="https://example.invalid/source", **fields))
        fg.q.atomic_json(self.root / review, dict(scope=kind, reviewer="independent fixture", decision="verified",
                         review_url="https://example.invalid/review", source=self.queue.pin(source)))
        fg.q.atomic_json(self.root / path, dict(source_record=self.queue.pin(source), review_record=self.queue.pin(review)))

    def publish(self):
        git(self.root, "add", ".")
        git(self.root, "commit", "-qm", "Fixture evidence")
        git(self.root, "push", "-q", "origin", "HEAD:main")
        return git(self.root, "rev-parse", "HEAD")

    def claim(self, queue=None, head=None, secret=None, ci=lambda *_: None):
        return fg.claim(queue or self.queue, self.session, secret or self.secret, self.cap, head or self.base, ci)

    def test_competing_clones_same_session_only_one_go_ahead(self):
        other = self.tmp / "other"
        git(self.tmp, "clone", "-q", str(self.remote), str(other))
        self.configure(other)
        barrier = threading.Barrier(2)
        publish = fg.publish
        def race(*args):
            barrier.wait(timeout=15)
            return publish(*args)
        with patch.object(fg, "publish", race), ThreadPoolExecutor(2) as pool:
            results = [pool.submit(self.claim, q) for q in (self.queue, self.make_queue(other))]
            errors = [r.exception() for r in results]
        self.assertEqual(sum(isinstance(e, fg.q.QueueError) for e in errors), 1)
        self.assertEqual(errors.count(None), 1)
        ledger = json.loads(git(self.remote, "show", "main:" + str(LEDGER)))
        row = ledger["assignments"].pop("bilhah")
        self.assertEqual(row["state"], "dispatched")
        self.assertEqual(ledger, self.before)

    def test_stale_expired_wrong_claimant_capacity_and_ci_refusals(self):
        with self.assertRaises(fg.q.QueueError):
            self.claim(head="0" * 40)
        with self.assertRaises(fg.q.QueueError):
            self.claim(secret=b"x" * 32)
        with patch.object(self.queue, "now", return_value="2026-12-13T16:51:00Z"), self.assertRaises(fg.q.QueueError):
            self.claim()
        self.envelope(fg.ADMISSION, "native-foreground-admission", dict(self.permit, provider_remaining_calls=1))
        self.base = self.publish()
        with self.assertRaises(fg.q.QueueError):
            self.claim()
        self.envelope(fg.ADMISSION, "native-foreground-admission", self.permit)
        self.base = self.publish()
        def failed_ci(*_):
            raise fg.q.QueueError("CI unavailable")
        with self.assertRaisesRegex(fg.q.QueueError, "CI unavailable"):
            self.claim(ci=failed_ci)
        with self.assertRaises(fg.q.QueueError):
            self.claim(head=git(self.remote, "rev-parse", "main"))

    def test_explicit_unknown_claim_retains_outstanding_charge(self):
        self.envelope(fg.ADMISSION, "native-foreground-admission", dict(self.permit, provider_remaining_calls="unknown"))
        self.base = self.publish()
        cap = json.loads(self.cap.read_bytes())
        self.cap.write_text(json.dumps(dict(cap, provider_remaining_calls="unknown")))
        self.claim()
        ledger = json.loads(git(self.remote, "show", "main:" + str(LEDGER)))
        ledger["assignments"].pop("bilhah")
        self.assertEqual(ledger, self.before)

    def test_capacity_evidence_and_actual_limits(self):
        key = "provider_remaining_calls"
        live = {key: "unknown", "service_limit_reached": False}
        rows = self.before["assignments"]
        rows["tubalcain"]["authorized_at"] = "2026-12-11T12:00:00Z"
        for permit, cap in [
                ({}, live), ({key: None}, dict(live, provider_remaining_calls=None)),
                ({key: "unknown"}, dict(live, service_limit_reached=True)),
                ({key: "unknown"}, dict(live, provider_remaining_calls=0)),
                ({key: "unknown"}, dict(live, provider_daily_limit=0, provider_other_calls_today=0)),
                ({key: "unknown"}, dict(live, provider_daily_limit=1, provider_other_calls_today=0)),
                ({key: "unknown", "service_limit_reached": True}, live),
                ({key: "unknown"}, dict(live, native_limit=1)),
                ({key: "unknown", "native_limit": 2}, live),
                ({"native_limit": 3, "reconciled_usage": 1, key: 3}, dict(live, provider_remaining_calls=3)),
                ({key: True}, dict(live, provider_remaining_calls=True))]:
            with self.subTest(permit=permit, cap=cap), self.assertRaises(fg.q.QueueError):
                fg.check_capacity(self.queue, permit, cap, rows)
        for day in ("11", "13"):
            rows["tubalcain"]["authorized_at"] = f"2026-12-{day}T12:00:00Z"
            fg.check_capacity(self.queue, {key: "unknown"},
                              dict(live, provider_daily_limit=2, provider_other_calls_today=0), rows)
        fg.check_capacity(self.queue, {"native_limit": 3, "reconciled_usage": 1},
                          dict(live, provider_remaining_calls=2), rows)

    def test_import_exact_bytes_duplicate_decode_and_review(self):
        row = self.claim()
        candidate = self.tmp / "candidate"
        git(self.tmp, "clone", "-q", str(self.remote), str(candidate))
        self.configure(candidate)
        dest = fg.BASE / "originals/bilhah.png"
        (candidate / dest).parent.mkdir(parents=True)
        data = png(12)
        decision = dict(outcome="original-returned", origin_url="https://example.invalid/chat",
                        returned_at="2026-12-13T16:45:00Z", person_id="bilhah", attempt=row["attempt"], assignment=row["id"], extension="png",
                        owner_decision="accept-exact-original", independent_decision="visual-and-provenance-verified",
                        reported_prompt=row["prompt"], profile=row["profile"])
        for case in ("bad-decode", "wrong-digest", "duplicate", "good"):
            payload = {"bad-decode": b"broken", "duplicate": png(32)}.get(case, data)
            (candidate / dest).write_bytes(payload)
            git(candidate, "add", ".")
            git(candidate, "commit", "-qm", case)
            git(self.root, "fetch", "-q", str(candidate), "HEAD")
            source = git(self.root, "rev-parse", "FETCH_HEAD")
            if case == "duplicate":
                (self.root / "previous.png").write_bytes(payload)
            self.envelope(fg.DECISION, "foreground-original-import", dict(decision, source_commit=source,
                          bytes=len(payload), sha256="0" * 64 if case == "wrong-digest" else fg.sha(payload)))
            head = self.publish()
            if case == "good":
                receipt = fg.import_original(self.queue, head)
            else:
                with self.assertRaises(fg.q.QueueError):
                    fg.import_original(self.queue, head)
                self.assertFalse((self.root / dest).exists())
        self.assertEqual(receipt["kind"], "owner-supplied-foreground-original")
        self.assertEqual(subprocess.check_output(["git", "-C", str(self.remote), "show", "main:" + str(dest)]), data)
        ledger = json.loads(git(self.remote, "show", "main:" + str(LEDGER)))
        saved = ledger["assignments"].pop("bilhah")
        self.assertEqual(saved["attempt"], row["attempt"])
        self.assertEqual(saved["state"], "saved")
        self.assertEqual(ledger, self.before)
        self.assertTrue((self.root / fg.BASE / "keys/bilhah-foreground/key-001.png").exists())
        with self.assertRaises(fg.q.QueueError):
            fg.import_original(self.queue, git(self.remote, "rev-parse", "main"))
