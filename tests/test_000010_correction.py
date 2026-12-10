"""Exercise the approved second attempt using a local Git checkpoint and synthetic pixels."""
import json
from pathlib import Path
import subprocess
import tempfile
import unittest

from test_queue import MODULE, Queue, QueueError, png
from test_parallel_queue import state


class CorrectionTests(unittest.TestCase):
    def test_single_authorization_and_preserved_original(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp) / "repo"
            repo = Path(__file__).resolve().parents[1]
            subprocess.run(["git", "clone", "-q", "--shared", "--no-checkout", str(repo), str(root)], check=True)
            subprocess.run(["git", "-C", str(root), "checkout", "-q", MODULE.CORRECTION_BASE], check=True)
            q = Queue(root, publication_checker=lambda *_: MODULE.CORRECTION_BASE)
            sid = MODULE.CORRECTION_SCENE
            rid = "fixture-000010-attempt-02"
            prior = q.scene(state(root), sid)
            with self.assertRaises(QueueError):
                q.arm_correction(prior["claim"]["run_id"], MODULE.CORRECTION_BASE)
            with self.assertRaises(QueueError):
                q.arm_correction(rid, "a" * 40)
            for dest in (MODULE.CORRECTION_ORIGINAL + ".png", MODULE.CORRECTION_NOTES):
                occupied = root / dest
                occupied.write_bytes(b"Pre-existing evidence")
                with self.assertRaises(QueueError):
                    q.arm_correction(rid, MODULE.CORRECTION_BASE)
                self.assertEqual(b"Pre-existing evidence", occupied.read_bytes())
                occupied.unlink()
            event = q.arm_correction(rid, MODULE.CORRECTION_BASE)
            aid = event["assignment"]["id"]
            self.assertEqual(19, state(root)["control"]["max_generation_calls_total"])
            self.assertEqual(18, state(root)["control"]["max_generation_calls_per_day"])
            self.assertEqual(1, state(root)["control"]["max_generation_calls_per_run"])
            self.assertEqual(13, state(root)["parallel_batch"]["max_new_calls"])
            with self.assertRaises(QueueError):
                q.arm_correction("another", MODULE.CORRECTION_BASE)
            with self.assertRaises(QueueError):
                q.resume_worker("000004", "other", MODULE.CORRECTION_BASE, "Attempt to skip the held correction")
            path = root / MODULE.CORRECTION_PROMPT
            prompt = path.read_bytes()
            cap = Path(tmp) / "capability.json"
            params = {"prompt": prompt.decode(), "transparent_background": False}
            evidence = dict(access="available", tool="image_gen__imagegen", original_access="data_url",
                            scratch_directory=tmp, parameters=params)
            def claim(worker="000004", run=rid):
                return q.claim_worker(worker, aid, run, "scheduled", cap)
            for change in (dict(prompt=params["prompt"]+"\n"), dict(referenced_image_paths=[])):
                cap.write_text(json.dumps(dict(evidence, parameters={**params, **change})))
                with self.assertRaises(QueueError):
                    claim()
            cap.write_text(json.dumps(evidence))
            for worker, run in (("000005", rid), ("000004", "another")):
                with self.assertRaises(QueueError):
                    claim(worker, run)
            first = prior["artifacts"][0]
            file = root / first["path"]
            data = file.read_bytes()
            file.write_bytes(png(1))
            with self.assertRaises(QueueError):
                claim()
            file.write_bytes(data)
            claim()
            with self.assertRaises(QueueError):
                claim()
            with self.assertRaises(QueueError):
                q.begin(rid, sid, prior["attempts"][0]["prompt"]["path"], cap)
            q.begin(rid, sid, MODULE.CORRECTION_PROMPT, cap)
            dispatch = q.authorize(rid, sid, cap)
            q.verify_dispatch(rid, sid, dispatch["dispatch_id"], cap)
            with self.assertRaises(QueueError):
                q.authorize(rid, sid, cap)
            with self.assertRaises(QueueError):
                q.record(rid, sid, first["path"])
            second = MODULE.CORRECTION_ORIGINAL + ".png"
            (root / second).write_bytes(png(39))
            q.record(rid, sid, second)
            with self.assertRaises(QueueError):
                q.record(rid, sid, second)
            notes = MODULE.CORRECTION_NOTES
            (root / notes).write_text("Synthetic reviewer inspected this fixture.")
            for reviewer, dest in (("000004/worker", notes), ("000006/reviewer", prior["review"]["notes"]["path"])):
                with self.assertRaises(QueueError):
                    q.review(sid, reviewer, "accept", dest, True)
            q.review(sid, "000006/reviewer", "accept", notes, True)
            final = state(root)
            q.validate()
            scene = q.scene(final, sid)
            self.assertEqual(prior["review"], final["parallel_batch"]["correction"]["prior_review"])
            self.assertEqual(prior["claim"], final["parallel_batch"]["correction"]["prior_claim"])
            self.assertEqual(prior["artifacts"], scene["artifacts"][:1])
            self.assertEqual(prior["attempts"], scene["attempts"][:1])
            self.assertEqual(scene["artifacts"][1]["sha256"], scene["review"]["image_sha256"])
            self.assertEqual(1, q.limits(final, rid)["reserved_calls_run"])
