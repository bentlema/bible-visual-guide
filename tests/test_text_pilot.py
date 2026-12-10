"""Exercise the real incident queue with synthetic editorial decisions and no image calls."""
import json
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest

from test_queue import Queue, QueueError


class TextPilotTests(unittest.TestCase):
    def test_one_scene_per_slot_exact_text_and_single_dispatch(self):
        repo = Path(__file__).resolve().parents[1]
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp) / "checkout"
            subprocess.run(["git", "clone", "-q", "--shared", "--no-checkout", str(repo), str(root)], check=True)
            subprocess.run(["git", "-C", str(root), "checkout", "-q", "5205a231dbfec266fd4f838370c5179f3c1790fc"], check=True)
            q = Queue(root, publication_checker=lambda *_: "1" * 40)
            s = json.loads(q.path.read_text())
            batch = s["parallel_batch"]
            batch["text_only_pilot"] = {"version": 1, "reviews": {}}
            s["control"].update(enabled=False, stop_reason="text_only_editorial_review", max_generation_calls_per_run=1)
            q.path.write_text(json.dumps(s))
            cap = Path(tmp) / "cap.json"
            sid = batch["assignments"]["000004"][0]["scene_id"]
            def claim():
                return q.claim_worker("000004", batch["assignments"]["000004"][0]["id"],
                                      "fixture-run", "background_automation", cap)
            with self.assertRaises(QueueError):
                claim()
            for slot in batch["assignments"].values():
                scene = q.scene(s, slot[0]["scene_id"])
                for field in ("brief_path", "prompt_path"):
                    path = Path(scene[field])
                    path = path.with_stem(path.stem + "-text-v1")
                    shutil.copyfile(repo / path, root / path)
                receipt = root / "production/editorial" / (scene["id"] + "-text-v1-review.json")
                receipt.write_text(json.dumps(dict(scene_id=scene["id"], reviewer="000006", decision="ready",
                    inputs=q.pilot_inputs(scene), findings="isolated test fixture")))
            q.activate_text_pilot("1" * 40)
            prompt = f"production/prompts/{sid}-text-v1.txt"
            params = dict(prompt=(root / prompt).read_text(), transparent_background=False)
            evidence = dict(access="available", tool="image_gen__imagegen", original_access="data_url",
                            scratch_directory=tmp, parameters=params)
            for invalid in (dict(params, referenced_image_paths=[]), dict(params, num_last_images_to_include=1),
                            dict(params, prompt=params["prompt"].strip())):
                cap.write_text(json.dumps(dict(evidence, parameters=invalid)))
                with self.assertRaises(QueueError):
                    claim()
            cap.write_text(json.dumps(evidence))
            with self.assertRaises(QueueError):
                q.text_preflight(q.scene(s, batch["assignments"]["000004"][1]["scene_id"]), cap)
            claim()
            with self.assertRaises(QueueError):
                q.begin("fixture-run", sid, q.scene(s, sid)["prompt_path"], cap)
            q.begin("fixture-run", sid, prompt, cap)
            dispatch = q.authorize("fixture-run", sid, cap)
            self.assertTrue(q.verify_dispatch("fixture-run", sid, dispatch["dispatch_id"], cap)["publication_verified"])
            with self.assertRaises(QueueError):
                q.authorize("fixture-run", sid, cap)
            self.assertEqual(q.limits(json.loads(q.path.read_text()), "fixture-run")["remaining_run"], 0)
