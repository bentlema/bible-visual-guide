"""Exercise retirement against the immutable incident records, without native calls."""
import json
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest

from test_parallel_queue import record, review, state
from test_queue import MODULE, Queue, QueueError


class RetirementTests(unittest.TestCase):
    def test_spent_dispatch_preserved_four_ordered_first_attempts_only(self):
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(__file__).resolve().parents[1]
            root = Path(tmp) / "fixture"
            subprocess.run(["git", "clone", "-q", "--shared", "--no-checkout", str(repo), str(root)], check=True)

            def git(*args):
                return subprocess.check_output(["git", "-C", str(root), *args], text=True).strip()

            def commit():
                git("add", ".")
                git("-c", "user.name=Test", "-c", "user.email=t@example.org", "commit", "-qm", "fixture snapshot")
                return git("rev-parse", "HEAD")

            git("checkout", "-q", MODULE.RETIREMENT_BASE)
            q = Queue(root, publication_checker=lambda *_: git("rev-parse", "HEAD"))
            sid = MODULE.RETIRED_SCENE
            before = state(root)
            original = q.scene(before, sid)
            with self.assertRaises((QueueError, OSError)):
                q.retire_000012(MODULE.RETIREMENT_BASE)
            shutil.copyfile(repo / MODULE.RETIREMENT_PROOF, root / MODULE.RETIREMENT_PROOF)
            # The independent pixel decision is allowed to land before retirement.
            review(q, root, "genesis-008-v020-v022")
            head = commit()
            with self.assertRaises(QueueError):
                q.retire_000012(MODULE.RETIREMENT_BASE)
            dest = root / f"assets/originals/{sid}.png"
            dest.write_bytes(b"possible evidence")
            with self.assertRaises(QueueError):
                q.retire_000012(head)
            dest.unlink()
            q.retire_000012(head)
            saved = state(root)
            self.assertFalse(saved["control"]["enabled"])
            self.assertEqual(saved["control"]["stop_reason"], MODULE.RETIREMENT_PAUSE)
            self.assertEqual(saved["runs"], before["runs"])
            self.assertEqual(q.limits(before), q.limits(saved))
            scene = q.scene(saved, sid)
            self.assertEqual(scene["claim"], original["claim"])
            self.assertEqual(scene["reconciliation"], original["reconciliation"])
            self.assertEqual({**original["attempts"][0], "status": MODULE.RETIRED}, scene["attempts"][0])
            self.assertEqual(scene["artifacts"], [])
            commit()
            with self.assertRaises(QueueError):
                q.retire_000012(git("rev-parse", "HEAD"))
            with self.assertRaises(QueueError):
                q.verify_dispatch(MODULE.RETIRED_RUN, sid, original["attempts"][0]["dispatch_id"])
            with self.assertRaises(QueueError):
                q.record(MODULE.RETIRED_RUN, sid, str(dest), recovered_by="fixture")
            # Verify the historical stop receipts fail closed on changed bytes.
            receipt = root / (MODULE.RETIREMENT_RECEIPT + ".json")
            data = receipt.read_bytes()
            receipt.write_bytes(data + b" ")
            with self.assertRaises(QueueError):
                q.validate()
            receipt.write_bytes(data)
            # The separate 000010 guard remains eligible at a free slot; exercise it in
            # the fixture, then restore the untouched published test checkpoint.
            saved_queue = q.path.read_bytes()
            q.arm_correction("fixture-direct-correction", git("rev-parse", "HEAD"))
            self.assertEqual(19, state(root)["control"]["max_generation_calls_total"])
            q.path.write_bytes(saved_queue)
            runs = ["new-a-13", "new-b-19", "new-a-14", "new-b-20"]
            for idx, run_id in enumerate(runs):
                worker = MODULE.WORKERS[idx % 2]
                slot = q.slot(saved["parallel_batch"], worker)
                assignment = slot[4 + idx // 2]
                scene_id = assignment["scene_id"]
                q.resume_worker(worker, run_id, git("rev-parse", "HEAD"), "Previous scheduler result and ownership verified")
                commit()
                prompt = MODULE.text_paths(q.scene(saved, scene_id), True)[1]
                cap = Path(tmp) / "cap.json"
                cap.write_text(json.dumps(dict(access="available", tool="image_gen__imagegen",
                    original_access="data_url", scratch_directory=tmp,
                    parameters=dict(prompt=(root / prompt).read_bytes().decode(), transparent_background=False))))
                q.claim_worker(worker, assignment["id"], run_id, "scheduled", cap)
                q.begin(run_id, scene_id, prompt, cap)
                dispatch = q.authorize(run_id, scene_id, cap)
                q.verify_dispatch(run_id, scene_id, dispatch["dispatch_id"], cap)
                record(q, root, scene_id, run_id, 100 + idx)
                review(q, root, scene_id)
                commit()
            final = state(root)
            self.assertEqual(18, q.limits(final)["reserved_calls_total"])
            self.assertFalse(final["control"]["enabled"])
            self.assertEqual(MODULE.RECOVERY_PAUSE, final["control"]["stop_reason"])
            self.assertEqual(scene, q.scene(final, sid))
            with self.assertRaises(QueueError):
                q.close_batch(MODULE.TEST_03, git("rev-parse", "HEAD"))
            # Bookkeeping only. This test does not approve the appearance of any character.
            q.arm_correction("fixture-exclusive-000010", git("rev-parse", "HEAD"))
            self.assertEqual(19, state(root)["control"]["max_generation_calls_total"])
            self.assertEqual(18, q.limits(state(root))["reserved_calls_total"])
