"""Test 02 recovery and Test 03 transitions on isolated Git refs without making image calls."""
import importlib.util
import json
from pathlib import Path
import shutil
import tempfile
import unittest

from test_parallel_queue import record, review, state
import test_parallel_queue as parallel_fixtures
from test_queue import Queue, QueueError, png

REPO = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("queue_under_test", REPO / "scripts/queue.py")
queue_module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(queue_module)
INCIDENT = queue_module.TEST_02_INCIDENT_HEAD
SCENES = queue_module.TEST_03_SCENES
PLAN = "production/editorial/parallel-test-03-draft.json"
SCHEDULER = "production/runs/parallel-test-02-scheduler-completion.json"
NOW = "2026-12-10T02:45:00Z"


class Test03QueueTests(unittest.TestCase):
    git = staticmethod(parallel_fixtures.GitConcurrencyTests.git)
    config = parallel_fixtures.GitConcurrencyTests.config
    clone = parallel_fixtures.GitConcurrencyTests.clone
    head = parallel_fixtures.GitConcurrencyTests.head
    commit = parallel_fixtures.GitConcurrencyTests.commit
    publish = parallel_fixtures.GitConcurrencyTests.publish

    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.remote = self.root / "bentlema/bible-visual-guide.git"
        self.remote.parent.mkdir()
        self.git(self.root, "init", "--bare", "--initial-branch=main", str(self.remote))
        self.seed = self.root / "seed"
        self.git(self.root, "clone", "--shared", "--no-checkout", str(REPO), str(self.seed))
        self.git(self.seed, "checkout", "--detach", INCIDENT)
        self.git(self.seed, "remote", "set-url", "origin", str(self.remote))
        self.config(self.seed)
        self.git(self.seed, "push", "origin", "HEAD:refs/heads/main")
        self.capability = self.root / "native-capability.json"

    def queue(self, root):
        return Queue(root, now=lambda: NOW)

    def preflight(self, root, sid):
        q = self.queue(root)
        scene = q.scene(state(root), sid)
        fixture = self.root / "transport-readback"
        shutil.copyfile(root / scene["reference_paths"][0], fixture)
        spec = {"access": "available", "tool": "image_gen__imagegen", "original_access": "data_url",
                "reference_limit": None, "historical_receipt": queue_module.LOCAL_LIMIT_RECEIPT,
                "current_contract": {"parameter": "referenced_image_paths", "ordered_local_paths_permitted": True,
                                     "observation": "fixture contract accepts ordered local paths"},
                "transport_fixture": str(fixture), "scratch_directory": str(self.root),
                "inputs": q.editorial_inputs(scene),
                "parameters": {"referenced_image_paths": [str(root / path) for path in scene["reference_paths"]],
                               "prompt": (root / scene["prompt_path"]).read_text(encoding="utf-8"),
                               "transparent_background": False}}
        self.capability.write_text(json.dumps(spec))
        return spec

    def stage_plan(self):
        plan = json.loads((REPO / PLAN).read_text())
        shutil.copyfile(REPO / "catalog/genesis-scene-plan.json", self.seed / "catalog/genesis-scene-plan.json")
        for item in plan["scenes"]:
            for key in ("brief_path", "prompt_path"):
                shutil.copyfile(REPO / item[key], self.seed / item[key])
        (self.seed / PLAN).write_text(json.dumps(plan))
        return plan

    def approve_fixture_plan(self, plan):
        q = self.queue(self.seed)
        for scene in plan["scenes"]:
            path = f"production/editorial/fixture-{scene['id']}.json"
            (self.seed / path).write_text(json.dumps({"scene_id": scene["id"], "decision": "ready",
                  "author": "fixture-author", "reviewer": "fixture-reviewer", "inputs": q.editorial_inputs(scene)}))
            scene["editorial_review"] = queue_module.fingerprint(self.seed, path)
        (self.seed / PLAN).write_text(json.dumps(plan))
        self.publish(self.seed)

    def test_reference_cap_rejects_before_claim(self):
        root = self.seed
        q = self.queue(root)
        scene = state(root)["scenes"][-2]
        with self.assertRaises(QueueError):
            q.reference_cap(scene)
        refs = scene["reference_paths"]
        for size in range(1, 6):
            q.reference_cap({**scene, "reference_paths": refs[:size]})
        self.assertTrue(q.validate()["valid"])

    def test_published_incident_and_finite_two_slot_batch(self):
        root = self.seed
        q = self.queue(root)
        before = state(root)
        shutil.copyfile(REPO / SCHEDULER, root / SCHEDULER)
        self.publish(root)
        with self.assertRaises(QueueError):
            q.resolve_test02(INCIDENT)
        receipt = next((root / "production/runs").glob("worker-a-21381*.json"))
        original = receipt.read_bytes()
        data = json.loads(original)
        data["image_call"]["outcome"] = "timeout_possibly_rendered"
        receipt.write_text(json.dumps(data))
        self.publish(root)
        with self.assertRaises(QueueError):
            q.resolve_test02(self.head(root))
        receipt.write_bytes(original)
        self.publish(root)
        audit = q.resolve_test02(self.head(root))
        self.assertFalse(audit["budget_refunded"])
        self.assertEqual([a["reserved_calls_retained"] for a in audit["outcomes"]], [1, 0])
        self.assertEqual(q.status()["limits"]["reserved_calls_total"], 6)
        self.assertEqual(state(root)["runs"], before["runs"])
        self.assertEqual([s["status"] for s in state(root)["scenes"][-2:]], ["validation_rejected", "claim_cancelled"])
        self.publish(root)
        with self.assertRaises(QueueError):
            q.resolve_test02(self.head(root))
        q.close_batch("parallel-test-02", self.head(root))
        self.publish(root)

        plan = self.stage_plan()
        self.assertTrue(q.check_plan("parallel-test-03", PLAN)["draft_valid"])
        scene = plan["scenes"][0]
        scene["reference_paths"].extend(["assets/paintings/genesis-07.jpg", "assets/paintings/genesis-08.jpg"])
        (root / PLAN).write_text(json.dumps(plan))
        with self.assertRaisesRegex(QueueError, "distinct native references"):
            q.check_plan("parallel-test-03", PLAN)
        plan = self.stage_plan()
        self.publish(root)
        with self.assertRaisesRegex(QueueError, "Independent editorial review"):
            q.rollover("parallel-test-02", "parallel-test-03", self.head(root), PLAN)
        self.approve_fixture_plan(plan)
        approved_plan = (root / PLAN).read_bytes()
        plan["scenes"][0]["reference_paths"].reverse()
        (root / PLAN).write_text(json.dumps(plan))
        with self.assertRaisesRegex(QueueError, "fingerprints"):
            q.check_plan("parallel-test-03", PLAN)
        (root / PLAN).write_bytes(approved_plan)
        q.rollover("parallel-test-02", "parallel-test-03", self.head(root), PLAN)
        self.publish(root)
        self.assertFalse(q.status()["enabled"])
        q.arm_batch("parallel-test-03", self.head(root))
        self.publish(root)
        assignments = q.assign_workers()["assignments"]
        self.assertEqual([len(slot) for slot in assignments.values()], [6, 6])
        self.publish(root)
        queue_path = root / "production/queue.json"
        original_queue = queue_path.read_bytes()
        tampered = state(root)
        tampered["parallel_batch"]["assignments"]["000005"][0]["scene_id"] = SCENES[0]
        queue_path.write_text(json.dumps(tampered))
        with self.assertRaisesRegex(QueueError, "canonical assignments"):
            q.validate()
        queue_path.write_bytes(original_queue)
        first_scene = q.scene(state(root), SCENES[0])
        attestation = root / first_scene["editorial_review"]["path"]
        approved_attestation = attestation.read_bytes()
        attestation.write_bytes(approved_attestation + b" ")
        with self.assertRaisesRegex(QueueError, "Independent editorial review changed"):
            q.validate()
        attestation.write_bytes(approved_attestation)
        other = self.clone("competing-slot")
        for worker, run_id in (("000004", "finite-a"), ("000005", "finite-b")):
            sid = assignments[worker][0]["scene_id"]
            rid = assignments[worker][0]["id"]
            capability = self.preflight(root, sid)
            prior_claim_state = queue_path.read_bytes()
            for key, invalid in (("access", "blocked"), ("access", "unknown"), ("original_access", "unknown"),
                                 ("reference_limit", 1), ("historical_receipt", None), ("historical_receipt", "other"),
                                 ("current_contract", {**capability["current_contract"], "ordered_local_paths_permitted": False}),
                                 ("current_contract", {**capability["current_contract"], "parameter": "num_last_images_to_include"}),
                                 ("tool", "image_gen"), ("transport_fixture", str(root / "README.md")), ("parameters", {**capability["parameters"], "size": "1080p"})):
                self.capability.write_text(json.dumps({**capability, key: invalid}))
                with self.assertRaises(QueueError):
                    q.claim_worker(worker, rid, run_id, "background_automation", self.capability)
            self.assertEqual(queue_path.read_bytes(), prior_claim_state)
            self.assertEqual(q.test03_reference_cap({**capability, "reference_limit": 3}), 3)
            with self.assertRaises(QueueError):
                q.reference_cap({"id": sid, "reference_paths": list("abcde")}, q.test03_reference_cap(capability))
            self.preflight(root, sid)
            q.claim_worker(worker, rid, run_id, "background_automation", self.capability)
            self.publish(root)
        stale_scene = assignments["000005"][0]
        self.preflight(other, stale_scene["scene_id"])
        with self.assertRaises(QueueError):
            self.queue(other).claim_worker("000005", stale_scene["id"], "stale", "background_automation", self.capability)

        dispatches = {}
        for worker, run_id in (("000004", "finite-a"), ("000005", "finite-b")):
            sid = assignments[worker][0]["scene_id"]
            spec = self.preflight(root, sid)
            snapshot = queue_path.read_bytes()
            self.capability.write_text(json.dumps({**spec, "reference_limit": 2}))
            with self.assertRaises(QueueError):
                q.begin(run_id, sid, f"production/prompts/{sid}.txt", self.capability)
            self.assertEqual(queue_path.read_bytes(), snapshot)
            Path(spec["transport_fixture"]).write_bytes(b"damaged transport")
            self.capability.write_text(json.dumps(spec))
            with self.assertRaises(QueueError):
                q.begin(run_id, sid, f"production/prompts/{sid}.txt", self.capability)
            self.assertEqual(queue_path.read_bytes(), snapshot)
            self.preflight(root, sid)
            q.begin(run_id, sid, f"production/prompts/{sid}.txt", self.capability)
            self.publish(root)
            dispatches[worker] = q.authorize(run_id, sid, self.capability)["dispatch_id"]
            self.publish(root)
        for worker, run_id, color in (("000004", "finite-a", 30), ("000005", "finite-b", 31)):
            sid = assignments[worker][0]["scene_id"]
            self.preflight(root, sid)
            q.verify_dispatch(run_id, sid, dispatches[worker], self.capability)
            with self.assertRaises(QueueError):
                q.authorize(run_id, sid, self.capability)
            record(q, root, sid, run_id, color)
            self.publish(root)
        q.resume_worker("000005", "finite-b-continued", self.head(root), "Synthetic stopped invocation with only unused assignments remaining")
        self.publish(root)

        for worker, run_id, first_color in (("000004", "finite-a", 32), ("000005", "finite-b-continued", 38)):
            for index, item in enumerate(assignments[worker][1:]):
                sid = item["scene_id"]
                self.preflight(root, sid)
                q.claim_worker(worker, item["id"], run_id, "background_automation", self.capability)
                self.publish(root)
                q.begin(run_id, sid, f"production/prompts/{sid}.txt", self.capability)
                self.publish(root)
                q.authorize(run_id, sid, self.capability)
                self.publish(root)
                record(q, root, sid, run_id, first_color + index)
                self.publish(root)

        limits = q.status()["limits"]
        self.assertEqual((limits["reserved_calls_total"], limits["reserved_calls_today"]), (18, 18))
        self.assertEqual(limits["remaining_total"], 0)
        self.assertEqual(limits["remaining_today"], 0)
        self.assertEqual(q.receipt("finite-a")["run"]["generation_calls"], 6)
        self.assertEqual(q.receipt("finite-b-continued")["run"]["generation_calls"], 5)
        with self.assertRaises(QueueError):
            q.claim_worker("000004", assignments["000004"][0]["id"], "replay", "background_automation", self.capability)
        for sid in SCENES:
            review(q, root, sid)
        self.publish(root)
        self.assertFalse(q.status()["enabled"])
        q.close_batch("parallel-test-03", self.head(root))
        self.publish(root)
        self.assertTrue(q.validate()["valid"])
        self.assertEqual((root / f"assets/originals/{SCENES[0]}.png").read_bytes(), png(30))
        self.assertEqual(len(state(root)["archived_batches"]), 3)
        with self.assertRaisesRegex(QueueError, "No other successor"):
            q.rollover("parallel-test-03", "parallel-test-04", self.head(root), PLAN)
