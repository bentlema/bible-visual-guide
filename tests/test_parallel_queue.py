"""Two-slot queue and real competing Git checkout tests. No image service or paid calls."""
from contextlib import redirect_stdout
from io import StringIO
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest
from unittest.mock import patch

from test_queue import MODULE, Queue, QueueError, png

REPO = "bentlema/bible-visual-guide"
A, B = "000004", "000005"
FIRST, SECOND, BLOCKED = "test-first", "test-second", "test-blocked"
NOW = "2026-12-09T21:00:00+00:00"


def make_fixture(root):
    (root / "production").mkdir(parents=True)
    (root / "assets" / "originals").mkdir(parents=True)
    (root / "assets/reference.png").write_bytes(png(250))
    (root / "production/brief.md").write_text("Test-only synthetic scene brief.\n")
    (root / "production/prompt.txt").write_text("Test-only synthetic generation prompt.\n")
    (root / ".gitignore").write_text(".production.lock\n__pycache__/\n")
    scenes = []
    for n, sid in enumerate((FIRST, SECOND, BLOCKED), 1):
        scenes.append({"id": sid, "production_sequence": f"VBG-{n:06}", "status": "pending",
                       "priority": n, "ready_for_generation": sid != BLOCKED,
                       "blocked_reason": "selection only" if sid == BLOCKED else None,
                       "brief_path": "production/brief.md", "prompt_path": "production/prompt.txt",
                       "reference_paths": ["assets/reference.png"], "attempts": [], "artifacts": [], "review": None})
    state = {"schema_version": 1, "repository": REPO,
             "control": {"enabled": True, "mode": "parallel_test", "allowed_scene_ids": [FIRST, SECOND],
                         "max_generation_calls_total": 2, "max_generation_calls_per_run": 1,
                         "max_generation_calls_per_day": 2, "daily_timezone": "America/Boise",
                         "stop_after_pilot": False},
             "parallel_batch": {"id": "test-batch", "workers": [A, B], "baseline_calls": 0,
                                "max_new_calls": 2, "assignments": {}},
             "scenes": scenes, "runs": []}
    (root / "production/queue.json").write_text(json.dumps(state, indent=2) + "\n")


def state(root):
    return json.loads((root / "production/queue.json").read_text())


def modify(root, fn):
    data = state(root)
    fn(data)
    (root / "production/queue.json").write_text(json.dumps(data, indent=2) + "\n")


def claim(q, root, worker, run_id):
    assignment = state(root)["parallel_batch"]["assignments"][worker]
    return q.claim_worker(worker, assignment["id"], run_id, "background_automation")


def record(q, root, scene, run_id, color):
    path = root / f"assets/originals/{scene}.png"
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(png(color))
    return q.record(run_id, scene, str(path))


def review(q, root, scene, decision="accept"):
    path = root / f"production/{scene}-review.md"
    path.write_text("Synthetic fixture review for deterministic queue tests only.\n")
    return q.review(scene, "test-reviewer", decision, str(path), True)


class ParallelQueueTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        make_fixture(self.root)
        self.q = Queue(self.root, publication_checker=lambda *_: "a" * 40, now=lambda: NOW)

    def test_distinct_stable_assignments_and_no_legacy_claim(self):
        created = self.q.assign_workers()["created"]
        self.assertEqual(created[A]["scene_id"], FIRST)
        self.assertEqual(created[B]["scene_id"], SECOND)
        self.assertEqual(self.q.assign_workers()["created"], {})
        with self.assertRaises(QueueError):
            self.q.claim_worker(A, created[B]["id"], "wrong", "foreground")
        with self.assertRaises(QueueError):
            self.q.claim("legacy", "foreground", 1)
        claim(self.q, self.root, A, "run-a")
        with self.assertRaises(QueueError):
            claim(self.q, self.root, A, "duplicate")
        claim(self.q, self.root, B, "run-b")
        self.assertTrue(self.q.validate()["valid"])

    def test_both_can_reserve_dispatch_save_and_review_then_pause(self):
        self.q.assign_workers()
        claim(self.q, self.root, A, "run-a")
        claim(self.q, self.root, B, "run-b")
        self.q.begin("run-a", FIRST, "production/prompt.txt")
        self.q.begin("run-b", SECOND, "production/prompt.txt")
        a = self.q.authorize("run-a", FIRST)
        b = self.q.authorize("run-b", SECOND)
        # Check the worker-facing CLI JSON against this invocation's independent expectations.
        stdout = StringIO()
        argv = ["queue.py", "verify-dispatch", "--run-id", "run-a", "--scene", FIRST,
                "--dispatch-id", a["dispatch_id"]]
        with patch("sys.argv", argv), patch.object(MODULE, "Queue", return_value=self.q), redirect_stdout(stdout):
            self.assertEqual(MODULE.main(), 0)
        proof = json.loads(stdout.getvalue())
        self.assertIs(proof["publication_verified"], True)
        self.assertEqual(proof["published_commit"], "a" * 40)
        self.assertEqual(proof["run_id"], "run-a")
        self.assertEqual(proof["scene_id"], FIRST)
        self.assertEqual(proof["dispatch_id"], a["dispatch_id"])
        self.assertTrue(self.q.verify_dispatch("run-b", SECOND, b["dispatch_id"])["publication_verified"])
        with self.assertRaises(QueueError):
            self.q.authorize("run-a", FIRST)
        with self.assertRaises(QueueError):
            self.q.verify_dispatch("run-a", FIRST, b["dispatch_id"])
        with self.assertRaises(QueueError):
            self.q.verify_dispatch("run-b", FIRST, a["dispatch_id"])
        record(self.q, self.root, FIRST, "run-a", 5)
        record(self.q, self.root, SECOND, "run-b", 6)
        self.assertEqual(self.q.status()["limits"]["reserved_calls_total"], 2)
        review(self.q, self.root, FIRST)
        self.assertTrue(self.q.status()["enabled"])
        review(self.q, self.root, SECOND)
        self.assertFalse(self.q.status()["enabled"])
        self.assertEqual(self.q.status()["blocked_reason"], "parallel_test_complete")
        self.assertEqual(self.q.status()["next_outside_allowlist"], BLOCKED)
        self.assertTrue(self.q.validate()["valid"])

    def test_revision_pauses_after_last_review_without_retry(self):
        self.q.assign_workers()
        for w, sid, rid, color in ((A, FIRST, "run-a", 11), (B, SECOND, "run-b", 12)):
            claim(self.q, self.root, w, rid)
            self.q.begin(rid, sid, "production/prompt.txt")
            self.q.authorize(rid, sid)
            record(self.q, self.root, sid, rid, color)
        review(self.q, self.root, FIRST, "needs_revision")
        review(self.q, self.root, SECOND)
        self.assertFalse(self.q.status()["enabled"])
        self.assertEqual(self.q.status()["blocked_reason"], "parallel_test_needs_revision")
        with self.assertRaises(QueueError):
            self.q.assign_workers()

    def test_uncertain_dispatch_blocks_new_dispatch_but_keeps_saved_original_possible(self):
        self.q.assign_workers()
        claim(self.q, self.root, A, "run-a")
        claim(self.q, self.root, B, "run-b")
        self.q.begin("run-a", FIRST, "production/prompt.txt")
        self.q.begin("run-b", SECOND, "production/prompt.txt")
        a = self.q.authorize("run-a", FIRST)
        self.q.block("run-b", SECOND, "Uncertain generation outcome, do not retry")
        self.assertFalse(self.q.status()["enabled"])
        with self.assertRaises(QueueError):
            self.q.verify_dispatch("run-a", FIRST, a["dispatch_id"])
        with self.assertRaises(QueueError):
            self.q.authorize("run-b", SECOND)
        # A may already have generated before B blocked; preservation must still work.
        record(self.q, self.root, FIRST, "run-a", 20)
        self.assertEqual(self.q.status()["limits"]["reserved_calls_total"], 2)

    def test_budget_and_wrong_prompt_fail_closed(self):
        self.q.assign_workers()
        claim(self.q, self.root, A, "run-a")
        claim(self.q, self.root, B, "run-b")
        with self.assertRaises(QueueError):
            self.q.begin("run-a", FIRST, "production/brief.md")
        self.q.begin("run-a", FIRST, "production/prompt.txt")
        modify(self.root, lambda s: s["control"].update(max_generation_calls_total=1))
        with self.assertRaises(QueueError):
            self.q.begin("run-b", SECOND, "production/prompt.txt")
        a = self.q.authorize("run-a", FIRST)
        modify(self.root, lambda s: s["control"].update(enabled=False))
        with self.assertRaises(QueueError):
            self.q.verify_dispatch("run-a", FIRST, a["dispatch_id"])

    def test_unapproved_scene_and_duplicate_assignment_rejected(self):
        modify(self.root, lambda s: s["control"].update(allowed_scene_ids=[FIRST, BLOCKED]))
        with self.assertRaises(QueueError):
            self.q.validate()
        modify(self.root, lambda s: s["control"].update(allowed_scene_ids=[FIRST, SECOND]))
        self.q.assign_workers()
        modify(self.root, lambda s: s["parallel_batch"]["assignments"][B].update(scene_id=FIRST))
        with self.assertRaises(QueueError):
            self.q.validate()

    def test_six_references_rejected_before_reservation(self):
        self.q.assign_workers()
        refs = ["assets/reference.png"]
        for index in range(5):
            path = f"assets/ref-{index}.png"
            (self.root / path).write_bytes(png(index))
            refs.append(path)
        modify(self.root, lambda data: data["scenes"][0].update(reference_paths=refs))
        with self.assertRaisesRegex(QueueError, "distinct native references"):
            claim(self.q, self.root, A, "over-cap")
        self.assertEqual(self.q.status()["limits"]["reserved_calls_total"], 0)
        self.assertEqual(self.q.status()["counts"]["claimed"], 0)

    def test_mismatched_output_filename_rejected(self):
        self.q.assign_workers()
        claim(self.q, self.root, A, "run-a")
        self.q.begin("run-a", FIRST, "production/prompt.txt")
        self.q.authorize("run-a", FIRST)
        path = self.root / "assets/originals/wrong.png"
        path.write_bytes(png(23))
        with self.assertRaises(QueueError):
            self.q.record("run-a", FIRST, str(path))


class GitConcurrencyTests(unittest.TestCase):
    """Actual Git push conflict from two independent clones, followed by safe replay of only state."""
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        self.remote = self.root / "bentlema/bible-visual-guide.git"
        self.remote.parent.mkdir()
        self.git(self.root, "init", "--bare", "--initial-branch=main", str(self.remote))
        self.seed = self.root / "seed"
        self.seed.mkdir()
        make_fixture(self.seed)
        self.git(self.seed, "init", "--initial-branch=main")
        self.config(self.seed)
        self.git(self.seed, "remote", "add", "origin", str(self.remote))
        self.publish(self.seed)

    @staticmethod
    def git(root, *args, check=True):
        return subprocess.run(["git", "-C", str(root), *args], check=check, capture_output=True, text=True, timeout=20)

    def config(self, root):
        self.git(root, "config", "user.name", "Queue Test")
        self.git(root, "config", "user.email", "queue-test@example.invalid")

    def clone(self, name):
        path = self.root / name
        self.git(self.root, "clone", str(self.remote), str(path))
        self.config(path)
        return path

    def queue(self, root):
        return Queue(root, now=lambda: NOW)

    def commit(self, root):
        self.git(root, "add", ".")
        self.git(root, "commit", "-m", "Synthetic test transition")

    def publish(self, root):
        self.commit(root)
        self.git(root, "push", "origin", "HEAD:main")

    def head(self, root):
        return self.git(root, "rev-parse", "HEAD").stdout.strip()

    def stage_editorial(self, root):
        editorial = root / "production/editorial"
        editorial.mkdir()
        catalog_dir = root / "catalog"
        catalog_dir.mkdir()
        scenes = []
        q = self.queue(root)
        for n, sid in enumerate(("new-first", "new-second"), 4):
            scene = {"id": sid, "production_sequence": f"VBG-{n:06}", "chapter": 6,
                     "verse_start": n, "verse_end": n, "title": sid,
                     "brief_path": f"production/scenes/{sid}.md", "prompt_path": f"production/prompts/{sid}.txt",
                     "reference_paths": ["assets/reference.png"]}
            for key in ("brief_path", "prompt_path"):
                path = root / scene[key]
                path.parent.mkdir(exist_ok=True)
                path.write_text(f"Test-only editorial fixture for {sid}\n")
            review_relative = f"production/editorial/{sid}.json"
            review_path = root / review_relative
            review_path.write_text(json.dumps({"scene_id": sid, "decision": "ready", "author": "test-author",
                                               "reviewer": "test-reviewer", "inputs": q.editorial_inputs(scene)}))
            raw = review_path.read_bytes()
            scene["editorial_review"] = {"path": review_relative, "bytes": len(raw),
                                         "sha256": hashlib.sha256(raw).hexdigest()}
            scenes.append(scene)
        (catalog_dir / "genesis-scene-plan.json").write_text(json.dumps({"scenes": scenes}))
        plan = editorial / "plan.json"
        plan.write_text(json.dumps({"batch_id": "parallel-test-91", "scenes": scenes}))
        return plan.relative_to(root)

    def test_rollover_and_archive_through_exact_published_checkpoints(self):
        root = self.seed
        q = self.queue(root)
        old_head = self.head(root)
        with self.assertRaisesRegex(QueueError, "terminal"):
            q.close_batch("test-batch", old_head)
        q.assign_workers()
        self.publish(root)
        for worker, sid, run_id, color in ((A, FIRST, "old-a", 10), (B, SECOND, "old-b", 20)):
            claim(q, root, worker, run_id)
            self.publish(root)
            q.begin(run_id, sid, "production/prompt.txt")
            self.publish(root)
            q.authorize(run_id, sid)
            self.publish(root)
            record(q, root, sid, run_id, color)
            self.publish(root)
            review(q, root, sid)
            self.publish(root)

        plan = self.stage_editorial(root)
        self.publish(root)
        prior_head = self.head(root)
        prior = state(root)
        self.assertEqual(q.status()["limits"]["reserved_calls_today"], 2)
        with self.assertRaisesRegex(QueueError, "expected head"):
            q.rollover("test-batch", "parallel-test-91", old_head, plan)
        q.rollover("test-batch", "parallel-test-91", prior_head, plan)
        rolled = state(root)
        self.assertFalse(rolled["control"]["enabled"])
        self.assertEqual(rolled["archived_batches"], [{"source_commit": prior_head,
                         "control": prior["control"], "batch": prior["parallel_batch"]}])
        self.assertEqual(rolled["scenes"][:3], prior["scenes"])
        self.assertEqual(rolled["runs"], prior["runs"])
        self.assertEqual(q.status()["limits"]["remaining_today"], 2)
        with self.assertRaises(QueueError):
            q.arm_batch("parallel-test-91", prior_head)  # unpublished rollover
        self.publish(root)
        rolled_head = self.head(root)
        stale = self.clone("stale-arm")
        with self.assertRaisesRegex(QueueError, "explicit prepared"):
            q.arm_batch("test-batch", rolled_head)
        q.arm_batch("parallel-test-91", rolled_head)
        self.publish(root)
        with self.assertRaises(QueueError):
            self.queue(stale).arm_batch("parallel-test-91", rolled_head)
        fresh = self.clone("fresh-arm")
        created = self.queue(fresh).assign_workers()["created"]
        self.assertEqual([created[worker]["scene_id"] for worker in (A, B)], ["new-first", "new-second"])
        self.publish(fresh)
        root, q = fresh, self.queue(fresh)

        modifications = [
            lambda data: data["archived_batches"][0]["control"].update(max_generation_calls_total=3),
            lambda data: data["scenes"][0]["attempts"][0].update(run_id="old-b"),
            lambda data: data["control"].update(max_generation_calls_total=5),
            lambda data: data["parallel_batch"]["assignments"].pop(B),
            lambda data: data["parallel_batch"]["assignments"][A].update(id=prior["parallel_batch"]["assignments"][A]["id"]),
            lambda data: data["scenes"][1]["attempts"][0].update(id=data["scenes"][0]["attempts"][0]["id"]),
        ]
        qpath = root / "production/queue.json"
        original = qpath.read_bytes()
        for tamper in modifications:
            modify(root, tamper)
            with self.assertRaises(QueueError):
                q.validate()
            qpath.write_bytes(original)

        for worker, sid, run_id, color in ((A, "new-first", "new-a", 30), (B, "new-second", "new-b", 40)):
            claim(q, root, worker, run_id)
            self.publish(root)
            q.begin(run_id, sid, f"production/prompts/{sid}.txt")
            self.publish(root)
            q.authorize(run_id, sid)
            self.publish(root)
            record(q, root, sid, run_id, color)
            self.publish(root)
            review(q, root, sid)
            self.publish(root)
        self.assertEqual(q.status()["limits"]["remaining_total"], 0)
        self.assertFalse(q.status()["enabled"])
        q.close_batch("parallel-test-91", self.head(root))
        self.publish(root)
        final = self.clone("archived-final")
        self.assertTrue(self.queue(final).validate()["valid"])
        self.assertEqual(len(state(final)["archived_batches"]), 2)
        self.assertEqual((final / f"assets/originals/{FIRST}.png").read_bytes(), png(10))
        self.assertEqual((final / "assets/originals/new-second.png").read_bytes(), png(40))

    def test_real_non_fast_forward_claim_and_result_conflicts(self):
        coordinator = self.clone("coordinator")
        self.queue(coordinator).assign_workers()
        self.publish(coordinator)
        a, b = self.clone("a"), self.clone("b")
        claim(self.queue(a), a, A, "run-a")
        claim(self.queue(b), b, B, "run-b")
        self.commit(a)
        self.commit(b)
        self.git(a, "push", "origin", "HEAD:main")
        failed = self.git(b, "push", "origin", "HEAD:main", check=False)
        self.assertNotEqual(failed.returncode, 0)
        # Stale B cannot begin or authorize with its divergent commit.
        with self.assertRaises(QueueError):
            self.queue(b).begin("run-b", SECOND, "production/prompt.txt")
        b2 = self.clone("b-retry")
        claim(self.queue(b2), b2, B, "run-b")
        self.publish(b2)
        a2 = self.clone("a-begin")
        self.queue(a2).begin("run-a", FIRST, "production/prompt.txt")
        self.publish(a2)
        b3 = self.clone("b-begin")
        self.queue(b3).begin("run-b", SECOND, "production/prompt.txt")
        self.publish(b3)
        a3 = self.clone("a-dispatch")
        da = self.queue(a3).authorize("run-a", FIRST)["dispatch_id"]
        self.publish(a3)
        b4 = self.clone("b-dispatch")
        db = self.queue(b4).authorize("run-b", SECOND)["dispatch_id"]
        self.publish(b4)
        a4 = self.clone("a-result")
        b5 = self.clone("b-result")
        self.assertTrue(self.queue(a4).verify_dispatch("run-a", FIRST, da)["publication_verified"])
        self.assertTrue(self.queue(b5).verify_dispatch("run-b", SECOND, db)["publication_verified"])
        # Distinct in-flight dispatches and simultaneous result drafts on the same published base.
        record(self.queue(a4), a4, FIRST, "run-a", 30)
        record(self.queue(b5), b5, SECOND, "run-b", 31)
        self.commit(a4)
        self.commit(b5)
        self.git(a4, "push", "origin", "HEAD:main")
        self.assertNotEqual(self.git(b5, "push", "origin", "HEAD:main", check=False).returncode, 0)
        b6 = self.clone("b-result-reconcile")
        p = b6 / f"assets/originals/{SECOND}.png"
        p.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(b5 / f"assets/originals/{SECOND}.png", p)
        self.queue(b6).record("run-b", SECOND, str(p))
        self.publish(b6)
        final = self.clone("final")
        self.assertEqual((final / f"assets/originals/{FIRST}.png").read_bytes(), png(30))
        self.assertEqual((final / f"assets/originals/{SECOND}.png").read_bytes(), png(31))
        q = self.queue(final)
        self.assertEqual(q.status()["counts"]["generated"], 2)
        self.assertEqual(q.status()["limits"]["reserved_calls_total"], 2)
        review(q, final, FIRST)
        review(q, final, SECOND)
        self.publish(final)
        self.assertFalse(q.status()["enabled"])
        self.assertTrue(q.validate()["valid"])


if __name__ == "__main__":
    unittest.main()
