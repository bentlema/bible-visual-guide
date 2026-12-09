"""Fault and recovery tests: no image service, paid API, or network is used."""

from pathlib import Path
import hashlib
import importlib.util
import json
import struct
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch
import zlib


SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "queue.py"
SPEC = importlib.util.spec_from_file_location("visual_queue", SCRIPT)
MODULE = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(MODULE)
Queue, QueueError = MODULE.Queue, MODULE.QueueError


def png(color=0):
    def chunk(kind, payload):
        return struct.pack(">I", len(payload)) + kind + payload + struct.pack(">I", zlib.crc32(kind + payload) & 0xFFFFFFFF)
    header = struct.pack(">IIBBBBB", 1, 1, 8, 2, 0, 0, 0)
    return b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", header) + chunk(b"IDAT", zlib.compress(bytes([0, color, 3, 5]))) + chunk(b"IEND", b"")


class QueueTests(unittest.TestCase):
    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory()
        self.addCleanup(self.temporary.cleanup)
        self.root = Path(self.temporary.name)
        (self.root / "assets").mkdir()
        (self.root / "assets" / "originals").mkdir()
        (self.root / "production").mkdir()
        (self.root / "assets" / "reference.png").write_bytes(png(250))
        (self.root / "production" / "brief.md").write_text("The scene brief and Scripture scope.\n")
        (self.root / "production" / "prompt.md").write_text("An exact scene prompt with the approved style.\n")
        (self.root / "production" / "review.md").write_text("Viewed the actual image. Passage, composition and absence of lettering are acceptable.\n")
        self.ids = ["genesis-005-v018-v024", "genesis-005-v025-v027", "genesis-005-v028-v032", "genesis-006-v001-v004"]
        state = {"schema_version": 1, "repository": "bentlema/bible-visual-guide", "control": {
            "enabled": True, "mode": "pilot", "allowed_scene_ids": self.ids[:3], "max_generation_calls_total": 3,
            "max_generation_calls_per_run": 2, "max_generation_calls_per_day": 3, "daily_timezone": "America/Boise",
            "stop_after_pilot": True}, "scenes": [{"id": scene_id, "status": "pending", "priority": index,
            "brief_path": "production/brief.md", "reference_paths": ["assets/reference.png"], "attempts": [],
            "artifacts": [], "review": None} for index, scene_id in enumerate(self.ids)], "runs": []}
        self.state_path = self.root / "production" / "queue.json"
        self.write(state)
        self.queue = self.new_queue()

    def new_queue(self, checker=lambda root, repository: "a" * 40, now=lambda: "2026-12-09T18:00:00+00:00"):
        return Queue(self.root, publication_checker=checker, now=now)

    def read(self):
        return json.loads(self.state_path.read_text())

    def write(self, state):
        self.state_path.write_text(json.dumps(state))

    def reserve(self, run_id="run-one", index=0, count=1):
        self.queue.claim(run_id, "foreground", count)
        self.queue.begin(run_id, self.ids[index], "production/prompt.md")
        return self.queue.authorize(run_id, self.ids[index])

    def save(self, run_id="run-one", index=0):
        path = self.root / "assets" / "originals" / f"scene-{index}.png"
        path.write_bytes(png(index))
        return self.queue.record(run_id, self.ids[index], str(path))

    def accept(self, index=0):
        return self.queue.review(self.ids[index], "independent-reviewer", "accept", "production/review.md", True)

    def test_three_images_survive_fresh_queue_and_pause_before_fourth(self):
        self.reserve()
        self.save()
        self.accept()
        self.queue = self.new_queue()
        self.assertEqual(self.queue.status()["eligible"], [self.ids[1]])
        self.queue.claim("background-two", "background_automation", 2)
        for index in (1, 2):
            self.queue.begin("background-two", self.ids[index], "production/prompt.md")
            self.queue.authorize("background-two", self.ids[index])
            self.save("background-two", index)
            self.accept(index)
        report = self.new_queue().status()
        self.assertFalse(report["enabled"])
        self.assertEqual(report["blocked_reason"], "pilot_complete")
        self.assertEqual(report["next_outside_allowlist"], self.ids[3])
        self.assertEqual(report["limits"]["reserved_calls_total"], 3)
        self.assertEqual(self.queue.receipt("background-two")["run"]["generation_calls"], 2)
        self.assertEqual(self.queue.receipt("background-two")["run"]["usage"]["status"], "unavailable")
        self.assertTrue(self.queue.validate()["valid"])

    def test_two_processes_cannot_claim_same_scene(self):
        processes = [subprocess.Popen([sys.executable, str(SCRIPT), "--root", str(self.root), "claim",
                      "--run-id", name, "--kind", "foreground"], stdout=subprocess.PIPE, stderr=subprocess.PIPE)
                     for name in ("race-a", "race-b")]
        codes = []
        for process in processes:
            process.communicate(timeout=10)
            codes.append(process.returncode)
        self.assertEqual(sorted(codes), [0, 2])
        self.assertEqual(len(self.read()["runs"]), 1)
        self.assertEqual(self.queue.status()["counts"]["claimed"], 1)

    def test_failed_publication_does_not_reserve_or_spend_budget(self):
        self.queue.claim("run-one", "foreground", 1)
        def unpublished(root, repository):
            raise QueueError("Remote main advanced")
        other = self.new_queue(unpublished)
        before = self.state_path.read_bytes()
        with self.assertRaisesRegex(QueueError, "advanced"):
            other.begin("run-one", self.ids[0], "production/prompt.md")
        self.assertEqual(before, self.state_path.read_bytes())
        self.assertEqual(self.queue.status()["limits"]["reserved_calls_total"], 0)

    def test_authorize_rechecks_publication_and_prompt_integrity(self):
        self.queue.claim("run-one", "foreground", 1)
        self.queue.begin("run-one", self.ids[0], "production/prompt.md")
        def stale(root, repository):
            raise QueueError("Not current published main")
        with self.assertRaisesRegex(QueueError, "published"):
            self.new_queue(stale).authorize("run-one", self.ids[0])
        (self.root / "production" / "prompt.md").write_text("Changed after reservation")
        with self.assertRaisesRegex(QueueError, "inputs changed"):
            self.queue.authorize("run-one", self.ids[0])

    def test_dispatch_is_durable_and_cannot_be_authorized_twice_or_by_fresh_process(self):
        result = self.reserve()
        self.assertTrue(result["dispatch_recorded"])
        self.assertFalse(result["generation_authorized"])
        state = self.read()
        attempt = state["scenes"][0]["attempts"][0]
        self.assertEqual(attempt["status"], "dispatched")
        self.assertEqual(len(attempt["dispatch_id"]), 32)
        for queue in (self.queue, self.new_queue()):
            with self.assertRaisesRegex(QueueError, "already dispatched"):
                queue.authorize("run-one", self.ids[0])
        result = subprocess.run([sys.executable, str(SCRIPT), "--root", str(self.root), "authorize",
                                 "--run-id", "run-one", "--scene", self.ids[0]], capture_output=True, text=True)
        self.assertEqual(result.returncode, 2)
        self.assertIn("already dispatched", result.stderr)
        self.assertEqual(self.read(), state)
        self.assertTrue(self.queue.publication()["publication_verified"])
        self.assertEqual(self.read(), state)

    def test_authorize_honors_limits_tightened_after_reservation(self):
        self.queue.claim("run-one", "foreground", 1)
        self.queue.begin("run-one", self.ids[0], "production/prompt.md")
        original = self.read()
        for limit in ("max_generation_calls_total", "max_generation_calls_per_run", "max_generation_calls_per_day"):
            with self.subTest(limit=limit):
                state = json.loads(json.dumps(original))
                state["control"][limit] = 0
                self.write(state)
                with self.assertRaisesRegex(QueueError, "limits were tightened"):
                    self.queue.authorize("run-one", self.ids[0])
                self.assertEqual(self.read()["scenes"][0]["attempts"][0]["status"], "reserved")

    def test_authorize_rejects_changed_repository_or_mode(self):
        self.queue.claim("run-one", "foreground", 1)
        self.queue.begin("run-one", self.ids[0], "production/prompt.md")
        original = self.read()
        for field, value in (("repository", "different/repository"), ("mode", "production")):
            state = json.loads(json.dumps(original))
            if field == "repository":
                state[field] = value
            else:
                state["control"][field] = value
            self.write(state)
            with self.assertRaisesRegex(QueueError, "changed after reservation"):
                self.queue.authorize("run-one", self.ids[0])

    def test_uncertain_generation_stops_new_work_and_keeps_cost_reserved(self):
        self.reserve()
        self.queue.block("run-one", self.ids[0], "Tool response was lost; output may already exist")
        status = self.new_queue().status()
        self.assertEqual(status["blocked_reason"], "reconciliation_required")
        self.assertEqual(status["limits"]["reserved_calls_total"], 1)
        with self.assertRaises(QueueError):
            self.queue.claim("fresh-retry", "background_automation", 1)
        with self.assertRaises(QueueError):
            self.queue.begin("run-one", self.ids[0], "production/prompt.md")
        recovered = self.root / "assets" / "originals" / "recovered.png"
        recovered.write_bytes(png())
        with self.assertRaises(QueueError):
            self.queue.record("run-one", self.ids[0], str(recovered))
        self.queue.record("run-one", self.ids[0], str(recovered), recovered_by="recovery-operator")
        self.assertEqual(self.queue.status()["limits"]["reserved_calls_total"], 1)
        self.accept()
        self.assertEqual(self.queue.status()["eligible"], [self.ids[1]])

    def test_total_budget_cannot_be_avoided_with_new_run_id(self):
        state = self.read()
        state["control"]["max_generation_calls_total"] = 1
        self.write(state)
        self.reserve()
        self.save()
        self.accept()
        with self.assertRaisesRegex(QueueError, "limit"):
            self.queue.claim("new-id", "foreground", 1)

    def test_per_run_limit_is_checked_again_before_second_image(self):
        self.reserve(count=2)
        self.save()
        self.accept()
        state = self.read()
        state["control"]["max_generation_calls_per_run"] = 1
        self.write(state)
        with self.assertRaisesRegex(QueueError, "budget"):
            self.queue.begin("run-one", self.ids[1], "production/prompt.md")
        self.assertEqual(self.queue.status()["limits"]["reserved_calls_total"], 1)

    def test_daily_limit_uses_boise_midnight_and_retains_lifetime_budget(self):
        state = self.read()
        state["control"]["max_generation_calls_per_day"] = 1
        self.write(state)
        self.queue.now = lambda: "2026-12-10T06:55:00+00:00"
        self.reserve()
        self.save()
        self.accept()
        self.assertEqual(self.queue.status()["limits"]["day"], "2026-12-09")
        self.assertEqual(self.queue.status()["blocked_reason"], "generation_limit_reached")
        self.queue.now = lambda: "2026-12-10T07:05:00+00:00"
        status = self.queue.status()
        self.assertEqual(status["limits"]["day"], "2026-12-10")
        self.assertEqual(status["limits"]["reserved_calls_today"], 0)
        self.assertEqual(status["limits"]["reserved_calls_total"], 1)
        self.assertEqual(status["eligible"], [self.ids[1]])

    def test_truncated_or_corrupt_png_never_becomes_generated(self):
        self.reserve()
        path = self.root / "assets" / "originals" / "broken.png"
        original = png()
        for data in (original[:-5], original[:30] + b"broken" + original[36:]):
            path.write_bytes(data)
            before = self.state_path.read_bytes()
            with self.assertRaises(QueueError):
                self.queue.record("run-one", self.ids[0], str(path))
            self.assertEqual(before, self.state_path.read_bytes())

    def test_record_rejects_external_file_and_symlink_escape(self):
        self.reserve()
        with tempfile.TemporaryDirectory() as directory:
            outside = Path(directory) / "outside.png"
            outside.write_bytes(png())
            with self.assertRaisesRegex(QueueError, "inside"):
                self.queue.record("run-one", self.ids[0], str(outside))
            link = self.root / "assets" / "originals" / "escape.png"
            link.symlink_to(outside)
            with self.assertRaisesRegex(QueueError, "inside"):
                self.queue.record("run-one", self.ids[0], str(link))

    def test_same_image_cannot_be_counted_as_two_scenes(self):
        self.reserve()
        self.save()
        self.accept()
        self.queue.claim("run-two", "foreground", 1)
        self.queue.begin("run-two", self.ids[1], "production/prompt.md")
        self.queue.authorize("run-two", self.ids[1])
        with self.assertRaisesRegex(QueueError, "already assigned"):
            self.queue.record("run-two", self.ids[1], "assets/originals/scene-0.png")
        (self.root / "assets" / "originals" / "duplicate.png").write_bytes(png())
        with self.assertRaisesRegex(QueueError, "already assigned"):
            self.queue.record("run-two", self.ids[1], "assets/originals/duplicate.png")

    def test_reference_and_preserved_catalog_assets_cannot_count_as_new_generation(self):
        self.reserve()
        with self.assertRaisesRegex(QueueError, "assets/originals"):
            self.queue.record("run-one", self.ids[0], "assets/reference.png")
        copied = self.root / "assets" / "originals" / "copied.png"
        copied.write_bytes((self.root / "assets" / "reference.png").read_bytes())
        with self.assertRaisesRegex(QueueError, "reference image"):
            self.queue.record("run-one", self.ids[0], str(copied))
        copied.write_bytes(png(70))
        (self.root / "catalog").mkdir()
        catalog = {"artworks": [{"path": "assets/legacy.png", "sha256": hashlib.sha256(copied.read_bytes()).hexdigest()}]}
        (self.root / "catalog" / "artworks.json").write_text(json.dumps(catalog))
        with self.assertRaisesRegex(QueueError, "preserved catalog"):
            self.queue.record("run-one", self.ids[0], str(copied))
        self.assertEqual(self.read()["scenes"][0]["status"], "generating")

    def test_record_cannot_bypass_dispatch(self):
        self.queue.claim("run-one", "foreground", 1)
        self.queue.begin("run-one", self.ids[0], "production/prompt.md")
        with self.assertRaisesRegex(QueueError, "dispatch"):
            self.save()

    def test_acceptance_requires_actual_review_attestation_and_unchanged_image(self):
        self.reserve()
        self.save()
        with self.assertRaisesRegex(QueueError, "pixels"):
            self.queue.review(self.ids[0], "reviewer", "accept", "production/review.md", False)
        with self.assertRaisesRegex(QueueError, "independent"):
            self.queue.review(self.ids[0], "run-one", "accept", "production/review.md", True)
        (self.root / "assets" / "originals" / "scene-0.png").write_bytes(png(99))
        with self.assertRaisesRegex(QueueError, "changed"):
            self.accept()
        self.assertEqual(self.read()["scenes"][0]["status"], "generated")

    def test_accepted_artwork_cannot_be_overwritten_or_rereviewed(self):
        self.reserve()
        self.save()
        self.accept()
        with self.assertRaises(QueueError):
            self.queue.record("run-one", self.ids[0], "assets/originals/scene-0.png")
        with self.assertRaises(QueueError):
            self.accept()
        (self.root / "production" / "review.md").write_text("Different notes than those accepted earlier")
        with self.assertRaisesRegex(QueueError, "notes changed"):
            self.queue.validate()

    def test_corrupt_json_and_inconsistent_attempt_ledger_fail_closed(self):
        self.state_path.write_text('{"schema_version":1,"schema_version":1}')
        with self.assertRaisesRegex(QueueError, "Duplicate JSON"):
            self.queue.status()
        self.setUp()
        self.reserve()
        state = self.read()
        state["runs"][0]["generation_calls"] = 0
        self.write(state)
        with self.assertRaisesRegex(QueueError, "ledger"):
            self.queue.status()

    def test_immutable_scripture_hash_is_checked_before_any_transition(self):
        source = self.root / "production" / "scripture.txt"
        source.write_bytes(b"immutable scripture bytes")
        state = self.read()
        state["source_integrity"] = {"production/scripture.txt": hashlib.sha256(source.read_bytes()).hexdigest()}
        self.write(state)
        source.write_bytes(b"altered scripture bytes")
        with self.assertRaisesRegex(QueueError, "Immutable source"):
            self.queue.claim("new-run", "foreground", 1)

    def test_preexisting_generation_cannot_be_started_again(self):
        self.reserve()
        before = self.state_path.read_bytes()
        with self.assertRaisesRegex(QueueError, "unstarted claim"):
            self.new_queue().begin("run-one", self.ids[0], "production/prompt.md")
        with self.assertRaises(QueueError):
            self.new_queue().claim("replacement-run", "foreground", 1)
        self.assertEqual(before, self.state_path.read_bytes())


class PublicationTests(unittest.TestCase):
    def verify(self, status="", head="a" * 40, remote_head="a" * 40, remote="https://github.com/bentlema/bible-visual-guide.git"):
        def fake_git(root, *args):
            if args[:2] == ("remote", "get-url"):
                return remote
            if args[0] == "status":
                return status
            if args[0] == "rev-parse":
                return head
            if args[0] == "ls-remote":
                return remote_head + "\trefs/heads/main"
            raise AssertionError(args)
        with patch.object(MODULE, "git", side_effect=fake_git):
            return MODULE.verify_publication(Path("/unused"), "bentlema/bible-visual-guide")

    def test_exact_clean_published_commit_is_required(self):
        self.assertEqual(self.verify(), "a" * 40)
        with self.assertRaisesRegex(QueueError, "Commit and publish"):
            self.verify(status=" M production/queue.json")
        with self.assertRaisesRegex(QueueError, "live published"):
            self.verify(remote_head="b" * 40)
        with self.assertRaisesRegex(QueueError, "Origin"):
            self.verify(remote="https://github.com/another/repository.git")


if __name__ == "__main__":
    unittest.main()
