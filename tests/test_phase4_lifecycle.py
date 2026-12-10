"""Exercise the closed-ledger rollover and one-call worker through public entry points on synthetic outputs."""
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from phase4_preflight import (CORRECTION, MANIFEST, PHASE_4, REVIEWED_HEAD, REVIEW_URL, TASKS,
                              Queue, QueueError, fingerprint, rollover, strict_json)
from test_queue import png


class TrialLifecycle(unittest.TestCase):
    def test_closed_ledger_rollover_and_published_first_attempt(self):
        repo = Path(__file__).resolve().parents[1]
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp) / "fixture"
            subprocess.run(["git", "clone", "-q", "--shared", "--no-checkout", str(repo), str(root)], check=True)

            def git(*args):
                return subprocess.check_output(["git", "-C", str(root), *args], text=True).strip()

            def commit(msg):
                git("add", ".")
                git("-c", "user.name=Fixture", "-c", "user.email=fixture@example.org", "commit", "-qm", msg)
                return git("rev-parse", "HEAD")

            def data():
                return strict_json(root / "production/queue.json")

            def write(path, value):
                (root / path).write_text(json.dumps(value))

            git("checkout", "-q", REVIEWED_HEAD)
            now = "2026-12-10T22:30:00Z"
            q = Queue(root, publication_checker=lambda *_: git("rev-parse", "HEAD"), now=lambda: now)
            cap = Path(tmp) / "synthetic-capability.json"
            review = "production/editorial/phase4-genesis-48-v1-review.json"
            release = "production/editorial/phase4-release.json"
            write(review, {"author": "manifest", "reviewer": "editorial_review", "decision": "ready",
                           "manifest": fingerprint(root, MANIFEST), "reviewed_commit": REVIEWED_HEAD,
                           "review_url": REVIEW_URL})
            commit("Fixture editorial receipt")
            # This fixture exercises queue transactions. The visual approval validator has
            # its own fail-closed tests; a small committed token stands in for its receipt.
            checked = patch("phase4_preflight.verify_likenesses", return_value=fingerprint(root, review))
            checked.start()
            self.addCleanup(checked.stop)
            write(release, {"platform_day_cap": 14})
            with self.assertRaises(QueueError):
                rollover(q, git("rev-parse", "HEAD"), review, release)
            counter = 42
            results = {}
            latest = {}
            for path in sorted((root / "production/runs").glob("*cont-*-vbg-*.json")):
                entry = strict_json(path)
                if entry.get("original") and entry.get("scheduler", {}).get("run_id"):
                    rid, worker = entry["scheduler"]["run_id"], entry["worker"]
                    results[rid] = worker

            def generate(worker, assignment, rid, prompt, correction=False):
                nonlocal counter
                sid = assignment["scene_id"]
                cap.write_text(json.dumps(dict(access="available", tool="image_gen__imagegen",
                    original_access="data_url", scratch_directory=tmp,
                    parameters=dict(prompt=(root / prompt).read_bytes().decode(), transparent_background=False))))
                q.claim_worker(worker, assignment["id"], rid, "scheduled", cap)
                q.begin(rid, sid, prompt, cap)
                intent = q.authorize(rid, sid, cap)
                q.verify_dispatch(rid, sid, intent["dispatch_id"], cap)
                with self.assertRaises(QueueError):
                    q.authorize(rid, sid, cap)
                counter += 1
                suffix = "-attempt-02" if correction else ""
                original = f"assets/originals/{sid}{suffix}.png"
                (root / original).write_bytes(png(counter))
                q.record(rid, sid, original)
                seq = q.scene(data(), sid)["production_sequence"].lower()
                scheduler = f"synthetic-scheduler-{counter}"
                receipt = {"queue_run_id": rid, "scheduler": {"run_id": scheduler},
                           "original": fingerprint(root, original)}
                prefix = "production/runs/" + rid + "-" + sid
                write(f"{prefix}-{seq}.json", receipt)
                write(prefix + ".json", {**receipt, "run": q.run(data(), rid)})
                notes = f"production/reviews/{sid}{suffix}.md"
                (root / notes).write_text("Independent synthetic pixel decision.")
                if data()["parallel_batch"]["id"] == PHASE_4:
                    with self.assertRaises(QueueError):
                        q.review(sid, worker + "/fixture", "accept", notes, True)
                q.review(sid, "000006/fixture", "needs_revision" if sid == "genesis-009-v008-v011" else "accept", notes, True)
                results[scheduler] = worker
                latest[worker] = scheduler
                commit("Synthetic worker result and independent review")

            rid = "fixture-correction"
            event = q.arm_correction(rid, git("rev-parse", "HEAD"))
            commit("Arm fixture correction")
            generate("000004", event["assignment"], rid, f"production/prompts/{CORRECTION}-text-v2.txt", True)
            for worker, slot in data()["parallel_batch"]["assignments"].items():
                for a in slot:
                    if a["run_id"] is not None:
                        continue
                    rid = "fixture-" + a["scene_id"]
                    q.resume_worker(worker, rid, git("rev-parse", "HEAD"), "Previous fixture invocation is terminal with saved original.")
                    commit("Fixture continuation")
                    generate(worker, a, rid, f"production/prompts/{a['scene_id']}-text-v1.txt")

            q.close_batch("parallel-test-03", git("rev-parse", "HEAD"))
            closure = commit("Archive independently accepted synthetic Test 03")
            preserved = data()
            observation = {"platform_day_cap": 14, "calls_per_worker_run": 2, "observed_at": now, "unresolved_requests": [],
                           "closure_commit": closure, "push_ci": {"head_sha": closure, "event": "push",
                                                                  "conclusion": "success", "run_id": 123},
                           "worker_results": {rid: {"task_id": TASKS[w], "result_run_id": rid,
                              "recorded_status": "completed", "is_failure_message": False, "started_at": now,
                              "result_created_at": now, "completed_at": now} for rid, w in results.items()},
                           "latest_worker_runs": {w: {"run_id": rid, "schedule_status": "finished", "next_run_time": None,
                                    "recorded_status": "completed", "result_run_id": rid, "is_failure_message": False,
                                    "started_at": now, "result_created_at": now, "completed_at": now}
                                                  for w, rid in latest.items()}}
            write(release, dict(observation, unresolved_requests=["fixture"]))
            head = commit("Unresolved test evidence")
            with self.assertRaises(QueueError):
                rollover(q, head, review, release)
            self.assertEqual(preserved, data())
            observation["latest_worker_runs"]["000004"]["recorded_status"] = "in_progress"
            write(release, observation)
            head = commit("Stale-result readback while latest worker is active")
            with self.assertRaisesRegex(QueueError, "stale result"):
                rollover(q, head, review, release)
            observation["latest_worker_runs"]["000004"]["recorded_status"] = "completed"
            write(release, observation)
            head = commit("Matching synthetic worker and CI readbacks")
            proposal = rollover(q, head, review, release)
            self.assertFalse(proposal["production_enabled"])
            with self.assertRaises(QueueError):
                q.assign_workers()
            self.assertEqual(proposal["limits"]["available_today"], 1)
            self.assertEqual(preserved["scenes"], data()["scenes"][:len(preserved["scenes"])])
            self.assertEqual(preserved["runs"], data()["runs"])
            head = commit("Publish disabled synthetic rollout")
            q.arm_batch(PHASE_4, head)
            commit("Arm fixture trial")
            slots = q.assign_workers()["created"]
            commit("Assign reviewed scenes to two existing slots")
            self.assertEqual([24, 24], [len(slots[k]) for k in TASKS])
            first = slots["000004"][0]
            prompt = q.scene(data(), first["scene_id"])["prompt_path"]
            generate("000004", first, "fixture-phase4-first", prompt)
            self.assertEqual(q.limits(data())["remaining_today"], 0)
            self.assertEqual(q.limits(data())["remaining_total"], 47)
            self.assertEqual(q.limits(data(), "fixture-phase4-first")["remaining_run"], 1)
            q.validate()
            next_a = slots["000004"][1]
            next_prompt = q.scene(data(), next_a["scene_id"])["prompt_path"]
            now = "2026-12-11T08:00:00Z"
            q.resume_worker("000004", "fixture-phase4-next", git("rev-parse", "HEAD"), "Prior fixture worker has a terminal outcome.")
            commit("Resume slot after Boise midnight")
            generate("000004", next_a, "fixture-phase4-next", next_prompt)
            third = slots["000004"][2]
            generate("000004", third, "fixture-phase4-next", q.scene(data(), third["scene_id"])["prompt_path"])
            self.assertEqual(q.limits(data())["remaining_today"], 12)
            self.assertEqual(q.limits(data(), "fixture-phase4-next")["remaining_run"], 0)
            armed_state = data()
            armed_state["parallel_batch"]["prepared_from"] = git("rev-parse", "HEAD")
            write("production/queue.json", armed_state)
            with self.assertRaisesRegex(QueueError, "no further tranche|does not match its predecessor|not the Test 03 closure"):
                q.validate()
