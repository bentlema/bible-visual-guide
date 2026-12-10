"""Exercise both slots through the finite continuation using synthetic text and pixels."""
import json
from pathlib import Path
import subprocess
import tempfile
import unittest

from test_parallel_queue import record, review, state
from test_queue import MODULE, Queue, QueueError

BASE = "60a6250a95093898b5139d01790d1b8d987179fc"


class ContinuationTests(unittest.TestCase):
    def test_terminal_checkpoint_and_ten_exact_assignments(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp) / "repo"
            subprocess.run(["git", "clone", "-q", "--shared", "--no-checkout",
                            str(Path(__file__).resolve().parents[1]), str(root)], check=True)

            def git(*args):
                return subprocess.check_output(["git", "-C", str(root), *args], text=True).strip()

            def commit(message):
                git("add", ".")
                git("-c", "user.name=Test", "-c", "user.email=test@example.org", "commit", "-qm", message)
                return git("rev-parse", "HEAD")

            git("checkout", "-q", BASE)
            q = Queue(root, publication_checker=lambda *_: git("rev-parse", "HEAD"))
            original = state(root)
            for sid in MODULE.CONTINUATION_SCENES:
                scene = q.scene(original, sid)
                brief, prompt = MODULE.text_paths(scene, True)
                spec = f"art-direction/scenes/{sid}/v1.json"
                (root / brief).write_text(f"Fixture brief {sid}")
                (root / prompt).write_text(f"Fixture prompt {sid}")
                (root / spec).parent.mkdir(parents=True)
                style = "art-direction/styles/visual-bible/v1.json"
                pins = [MODULE.fingerprint(root, path) for path in (brief, prompt)]
                (root / spec).write_text(json.dumps(dict(scene_id=sid, production_sequence=scene["production_sequence"],
                    source_brief=pins[0], candidate_prompt=pins[1], style_profile=style, subjects=[], cast=[],
                    profile_fingerprints=[MODULE.fingerprint(root, style)],
                    editorial_references=[MODULE.fingerprint(root, p) for p in scene["reference_paths"]])))
            author = commit("Synthetic author inputs")
            with self.assertRaises((QueueError, OSError)):
                q.activate_text_continuation(author)
            for sid in MODULE.CONTINUATION_SCENES:
                paths = [*MODULE.text_paths(q.scene(original, sid), True), f"art-direction/scenes/{sid}/v1.json"]
                receipt = root / f"production/editorial/{sid}-continuation-v1-review.json"
                receipt.write_text(json.dumps(dict(scene_id=sid, author="000003", author_commit=author,
                    reviewer="000006", decision="ready", findings="synthetic regression fixture",
                    inputs=[MODULE.fingerprint(root, p) for p in paths])))
            head = commit("Synthetic independent review")
            with self.assertRaises(QueueError):
                q.activate_text_continuation(author)
            q.activate_text_continuation(head)
            commit("Fixture activation")
            slots = original["parallel_batch"]["assignments"]
            cap = Path(tmp) / "cap.json"
            for index in range(1, 6):
                for worker in MODULE.WORKERS:
                    a = slots[worker][index]
                    sid = a["scene_id"]
                    rid = f"fixture-{worker}-{index}"
                    q.resume_worker(worker, rid, git("rev-parse", "HEAD"), "Previous fixture invocation completed")
                    commit("Fixture continuation")
                    prompt = MODULE.text_paths(q.scene(original, sid), True)[1]
                    params = dict(prompt=(root / prompt).read_text(), transparent_background=False)
                    evidence = dict(access="available", tool="image_gen__imagegen", original_access="data_url",
                                    scratch_directory=tmp, parameters=params)
                    if index == 1:
                        cap.write_text(json.dumps(dict(evidence, parameters=dict(params, referenced_image_paths=[]))))
                        with self.assertRaises(QueueError):
                            q.claim_worker(worker, a["id"], rid, "scheduled", cap)
                        (root / prompt).write_text("Changed")
                        with self.assertRaises(QueueError):
                            q.validate()
                        (root / prompt).write_text(params["prompt"])
                    cap.write_text(json.dumps(evidence))
                    q.claim_worker(worker, a["id"], rid, "scheduled", cap)
                    q.begin(rid, sid, prompt, cap)
                    d = q.authorize(rid, sid, cap)
                    q.verify_dispatch(rid, sid, d["dispatch_id"], cap)
                    with self.assertRaises(QueueError):
                        q.authorize(rid, sid, cap)
                    record(q, root, sid, rid, 2 * index + MODULE.WORKERS.index(worker))
                    review(q, root, sid)
                    commit("Fixture saved and reviewed")
            final = state(root)
            self.assertEqual("parallel_test_complete", final["control"]["stop_reason"])
            self.assertFalse(final["control"]["enabled"])
            self.assertEqual(18, q.limits(final)["reserved_calls_total"])
            for sid in MODULE.PILOT_SCENES:
                self.assertEqual(q.scene(original, sid), q.scene(final, sid))
