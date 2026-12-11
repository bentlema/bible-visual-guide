"""Exercise issue 18 with isolated fixtures; no live queues, scheduled tasks, or native calls."""
import importlib.util
import json
from pathlib import Path
import subprocess
import tempfile
import unittest

from test_queue import png

SCRIPT = Path(__file__).resolve().parents[1] / "scripts/portrait_queue.py"
SPEC = importlib.util.spec_from_file_location("portrait_queue", SCRIPT)
module = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(module)
q = module.q


class PortraitQueueTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.tmp = Path(tmp.name)
        self.root = self.tmp / "checkout"
        self.ledger = module.PortraitQueue(self.root, publication=lambda *_: "a" * 40,
                                           now=lambda: "2026-12-11T05:00:00Z")
        self.put("scripts/portrait_queue.py", b"fixture")
        self.put("scripts/queue.py", b"helpers")
        self.put("production/queue.json", {"control": {"enabled": False}})
        self.put("art-direction/profiles/seth.json", {"id": "seth"})
        self.put("production/portraits/prompts/seth.txt", b"Paint Seth.")
        self.profile = self.ledger.pin("art-direction/profiles/seth.json")
        self.prompt = self.ledger.pin("production/portraits/prompts/seth.txt")
        self.row = dict(person_id="seth", book="Genesis", name="Seth", reference="Genesis 4:25",
                        profile=self.profile, prompt=self.prompt, reason="requested-revision")
        self.manifest = dict(schema_version=1, kind="issue-18-reference-portraits", total=1,
                             source_registry=[self.profile], entries=[self.row])
        self.put(module.MANIFEST, self.manifest)
        self.run_id = "12345678-9000-4000-8000-000000000001"
        self.review = dict(decision="ready", reviewer="000006", scheduler_run=self.run_id,
                           manifest=self.ledger.pin(module.MANIFEST), adapter=self.ledger.pin("scripts/portrait_queue.py"),
                           queue_helpers=self.ledger.pin("scripts/queue.py"))
        self.put(module.REVIEW, self.review)
        self.run_id = "12345678-9000-4000-8000-000000000002"
        self.cap = self.tmp / "capability.json"
        self.evidence = dict(task_id=module.WORKERS["000004"], scheduler_run=self.run_id, access="available",
                             tool="image_gen__imagegen", original_access="data_url", service_limit_reached=False,
                             scratch_directory=str(self.tmp / "staged"),
                             parameters={"prompt": "Paint Seth.", "transparent_background": False})
        (self.tmp / "staged").mkdir()
        self.cap.write_text(json.dumps(self.evidence))
        self.put("art-direction/reference-recovery/early.png", png(3))
        for args in (["init", "-q"], ["add", "."], ["-c", "user.name=fixture", "-c",
                     "user.email=test@example.invalid", "commit", "-qm", "Published assets fixture"]):
            subprocess.run(["git", "-C", str(self.root), *args], check=True)

    def put(self, path, body):
        p = self.root / path
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_bytes(body if isinstance(body, bytes) else json.dumps(body).encode())

    def assign(self):
        self.ledger.prepare()
        self.assignment = self.ledger.assign("seth", "000004")["id"]

    def op(self, action, **kwargs):
        return self.ledger.operate(action, "seth", "000004", self.assignment, self.run_id, self.cap, **kwargs)

    def test_finite_scope_immutable_inputs_review_and_narrative_hold(self):
        self.manifest["entries"].append(self.row)
        self.put(module.MANIFEST, self.manifest)
        with self.assertRaises(q.QueueError):
            self.ledger.prepare()
        self.manifest["entries"].pop()
        self.put(module.MANIFEST, self.manifest)
        self.put(module.REVIEW, {**self.review, "decision": "pending"})
        with self.assertRaises(q.QueueError):
            self.ledger.prepare()
        self.put(module.REVIEW, self.review)
        self.put("production/queue.json", {"control": {"enabled": True}})
        with self.assertRaises(q.QueueError):
            self.ledger.prepare()
        self.put("production/queue.json", {"control": {"enabled": False}})
        self.ledger.prepare()
        with self.assertRaises(q.QueueError):
            self.ledger.assign("adam", "000004")
        self.put(self.prompt["path"], b"Changed.")
        with self.assertRaises(q.QueueError):
            self.ledger.assign("seth", "000004")

    def test_published_once_only_dispatch_and_saved_receipt(self):
        self.assign()
        self.op("claim")
        with self.assertRaises(q.QueueError):
            self.op("claim")
        self.cap.write_text(json.dumps({**self.evidence, "provider_daily_limit": 0}))
        with self.assertRaises(q.QueueError):
            self.op("begin")
        self.cap.write_text(json.dumps(self.evidence))
        self.op("begin")
        dispatch = self.op("authorize")["dispatch"]
        with self.assertRaises(q.QueueError):
            self.op("authorize")
        original = self.tmp / "staged" / "result"
        original.write_bytes(png())
        with self.assertRaises(q.QueueError):
            self.op("record", dispatch=dispatch, original=original)
        self.ledger.publication = lambda *_: q.require(False, "Unpublished head")
        with self.assertRaises(q.QueueError):
            self.op("verify-dispatch", dispatch=dispatch)
        self.ledger.publication = lambda *_: "a" * 40
        self.assertTrue(self.op("verify-dispatch", dispatch=dispatch)["publication_verified"])
        with self.assertRaises(q.QueueError):
            self.op("verify-dispatch", dispatch=dispatch)
        original.write_bytes(png(3))
        with self.assertRaises(q.QueueError):
            self.op("record", dispatch=dispatch, original=original)
        original.write_bytes(png())
        row = self.op("record", dispatch=dispatch, original=original)
        self.assertEqual((self.root / row["original"]["path"]).read_bytes(), original.read_bytes())
        self.assertEqual(json.loads((self.root / row["receipt"]["path"]).read_text())["parameters"],
                         self.evidence["parameters"])
        with self.assertRaises(q.QueueError):
            self.ledger.assign("seth", "000005")
        with self.assertRaises(q.QueueError):
            self.op("record", dispatch=dispatch, original=original)

    def test_task_identity_preflight_and_new_day(self):
        self.assign()
        for patch in ({"task_id": module.WORKERS["000005"]}, {"service_limit_reached": True}, {"provider_remaining_calls": 0},
                      {"provider_daily_limit": 5, "provider_other_calls_today": 6},
                      {"parameters": {**self.evidence["parameters"], "referenced_image_paths": []}}):
            self.cap.write_text(json.dumps({**self.evidence, **patch}))
            with self.assertRaises(q.QueueError):
                self.op("claim")
        self.cap.write_text(json.dumps(self.evidence))
        self.op("claim")
        self.op("begin")
        dispatch = self.op("authorize")["dispatch"]
        self.ledger.now = lambda: "2026-12-11T08:00:00Z"
        with self.assertRaises(q.QueueError):
            self.op("verify-dispatch", dispatch=dispatch)
