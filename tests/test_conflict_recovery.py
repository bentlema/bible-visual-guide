"""Exercise incident release and competing worker publications on a real Git remote."""
import importlib.util
import json
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest
from unittest.mock import patch

from test_parallel_queue import GitConcurrencyTests as GitFixture, state
from test_queue import MODULE, QueueError, png
from test_test03_queue import Test03QueueTests as FiniteFixture, REPO


def load_helper():
    spec = importlib.util.spec_from_file_location("decision", REPO / "scripts/publication_decision.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


class Recovery(unittest.TestCase):
    git = staticmethod(GitFixture.git)
    config = GitFixture.config
    head = GitFixture.head
    commit = GitFixture.commit
    publish = GitFixture.publish
    preflight = FiniteFixture.preflight
    queue = FiniteFixture.queue

    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.remote = self.root / "bentlema/bible-visual-guide.git"
        self.remote.parent.mkdir()
        self.git(REPO, "clone", "--bare", "--shared", str(REPO), str(self.remote))
        self.git(self.remote, "update-ref", "refs/heads/main", MODULE.CONFLICT_HEAD)
        self.seed = self.clone("owner")
        self.capability = self.root / "cap.json"
        shutil.copyfile(REPO / MODULE.SCHEDULER_PROOF, self.seed / MODULE.SCHEDULER_PROOF)
        self.publish(self.seed)

    def clone(self, name):
        target = self.root / name
        self.git(REPO, "clone", "--shared", "-b", "main", str(self.remote), str(target))
        self.config(target)
        return target

    def test_release_evidence_and_retired_ownership(self):
        root = self.seed
        q = self.queue(root)
        with self.assertRaises(QueueError):
            q.release_test03_claim(MODULE.CONFLICT_HEAD)
        proof = root / MODULE.SCHEDULER_PROOF
        original = proof.read_bytes()
        for field, value in [("recorded_status", "in_progress"), ("id", "other")]:
            proof.write_bytes(original)
            doc = json.loads(original)
            doc["b"]["run"][field] = value
            proof.write_text(json.dumps(doc))
            self.publish(root)
            with self.assertRaises(QueueError):
                q.release_test03_claim(self.head(root))
        proof.write_bytes(original)
        self.publish(root)
        old = state(root)
        event = q.release_test03_claim(self.head(root))
        self.publish(root)
        new = state(root)
        sid = event["assignment"]["scene_id"]
        self.assertEqual(new["runs"], old["runs"])
        self.assertEqual(new["archived_batches"], old["archived_batches"])
        self.assertEqual(new["control"], old["control"])
        self.assertEqual(event["claim"], q.scene(old, sid)["claim"])
        self.assertEqual(q.status()["limits"]["reserved_calls_total"], 6)
        self.preflight(root, sid)
        for aid, rid in [(event["assignment"]["id"], "fresh"), (event["replacement_id"], MODULE.RELEASE_RUN)]:
            with self.assertRaises(QueueError):
                q.claim_worker("000005", aid, rid, "background_automation", self.capability)
        q.claim_worker("000005", event["replacement_id"], "fresh", "background_automation", self.capability)
        self.publish(root)
        q.begin("fresh", sid, f"production/prompts/{sid}.txt", self.capability)
        self.publish(root)
        with self.assertRaises(QueueError):
            q.release_test03_claim(self.head(root))
        self.assertEqual(q.status()["limits"]["reserved_calls_total"], 7)

    def test_five_conflicts_end_the_loop(self):
        helper = load_helper()
        observed = []
        def decide(root, draft, scene, worker, number):
            return ("reapply_on_live" if number < 5 else "stop_retry_limit"), "b" * 40
        with patch.object(helper, "decide", side_effect=decide), patch.object(helper, "git", return_value="b" * 40):
            result = helper.publication_loop(self.seed, MODULE.TEST_03_SCENES[0], "000004", "a" * 40,
                                             lambda: "c" * 40, lambda n, *_: observed.append(n), lambda _: None)
        self.assertEqual(observed, [1, 2, 3, 4, 5])
        self.assertEqual(result, "stop_retry_limit")

    def test_worker_conflicts_and_original_readback(self):
        owner = self.seed
        peer = self.clone("peer")
        a = state(owner)["parallel_batch"]["assignments"]["000004"][0]
        sid, worker, rid = a["scene_id"], "000004", "fixture-owner"
        image = f"assets/originals/{sid}.png"
        original = png(73)
        helper = load_helper()
        def build(stage):
            q = self.queue(owner)
            self.preflight(owner, sid)
            if stage == "claim":
                q.claim_worker(worker, a["id"], rid, "background_automation", self.capability)
            elif stage == "begin":
                q.begin(rid, sid, f"production/prompts/{sid}.txt", self.capability)
            elif stage == "authorize":
                q.authorize(rid, sid, self.capability)
            else:
                (owner / image).write_bytes(original)
                q.record(rid, sid, image)
            subprocess.run(["python3", str(REPO / "scripts/build_gallery.py"), "--root", str(owner)], check=True)
            self.commit(owner)
            return self.head(owner)
        for stage in ("claim", "begin", "authorize", "record"):
            draft = build(stage)
            self.assertEqual(helper.decide(owner, draft, sid, worker, 1)[0], "stop_uncertain_or_transport_error")
            self.git(peer, "pull", "--ff-only")
            path = f"production/runs/peer-{stage}.json"
            (peer / path).write_text("{}")
            self.publish(peer)
            self.assertNotEqual(self.git(owner, "push", "origin", "HEAD:main", check=False).returncode, 0)
            self.assertEqual(helper.decide(owner, draft, sid, worker, 5)[0], "stop_retry_limit")
            decision, live = helper.decide(owner, draft, sid, worker, 1)
            self.assertEqual(decision, "reapply_on_live")
            self.git(owner, "checkout", "--detach", live)
            draft = build(stage)
            self.git(owner, "push", "origin", "HEAD:main")
            self.assertEqual(helper.decide(owner, draft, sid, worker, 2)[0], "published_read_back")
            self.assertEqual((owner / path).read_text(), "{}")
            if stage == "authorize":
                with self.assertRaises(QueueError):
                    self.queue(owner).authorize(rid, sid, self.capability)
        self.git(peer, "pull", "--ff-only")
        self.assertEqual((peer / image).read_bytes(), original)
        self.assertEqual(self.queue(peer).status()["limits"]["reserved_calls_total"], 7)
        subprocess.run(["python3", str(REPO / "scripts/build_gallery.py"), "--root", str(peer), "--check"], check=True)


# Keep imported TestCase fixtures out of unittest discovery.
del GitFixture, FiniteFixture
