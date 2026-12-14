import hashlib
import json
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import Mock, patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import portrait_pair_admission as pair


class PairAdmissionTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        root = Path(temp.name)
        self.queue = Mock(root=root)
        self.queue.file.side_effect = lambda path: root / path
        self.queue.now.return_value = "2026-12-13T12:01:00+00:00"
        self.queue.manifest.return_value = {n: {"reason": "missing-first-candidate"} for n in "abcdefghij"}
        self.queue.pin.side_effect = lambda p: self.pin(str(p))
        self.keys = [bytes([n]) * 32 for n in (1, 2)]
        slots = {slot: {"people": list(group), "execution": slot + "-receiver",
                        "claimant_sha256": hashlib.sha256(key).hexdigest()}
                 for slot, group, key in zip(("first", "second"), ("abcde", "fghij"), self.keys)}
        self.controls = {"holds": pair.HOLDS, "service_limit_reached": False,
                         "executions": {k: r["execution"] for k, r in slots.items()}}
        self.write(str(pair.LEDGER), {"assignments": {}})
        for p in [str(pair.MANIFEST), *pair.PAIR_FILES]:
            self.write(p, {})
        self.source = {"session": "fixture-session", "author": "bentlema", "kind": pair.SCOPE, "slots": slots, "holds": pair.HOLDS,
                       "observed_at": "2026-12-13T12:00:00+00:00", "expires_at": "2026-12-13T12:30:00+00:00",
                       "source_url": "https://github.com/bentlema/bible-visual-guide/issues/21",
                       "service_limit_reached": False, "ledger": self.pin(str(pair.LEDGER)),
                       "manifest": self.pin(str(pair.MANIFEST)), "implementation": [self.pin(p) for p in pair.PAIR_FILES]}

    def pin(self, path):
        data = (self.queue.root / path).read_bytes()
        return {"path": path, "bytes": len(data), "sha256": hashlib.sha256(data).hexdigest()}

    def write(self, path, obj):
        file = self.queue.root / path
        file.parent.mkdir(parents=True, exist_ok=True)
        file.write_text(json.dumps(obj))
        return self.pin(path)

    def records(self):
        src = self.write("production/portraits/incidents/source.json", self.source)
        rev = self.write("production/portraits/incidents/review.json",
                         {"scope": pair.SCOPE, "source": src, "decision": "verified", "reviewer": "independent",
                          "review_url": "https://github.com/bentlema/bible-visual-guide/pull/26"})
        self.write(str(pair.ENVELOPE), {"source_record": src, "review_record": rev})
        return rev

    @patch.object(pair.q, "git", return_value="fixture")
    def test_private_receiver_and_review(self, git):
        rev = self.records()
        src = pair.read_admission(self.queue, rev, self.controls)
        pair.bind_receiver(src, "first", "first-receiver", self.keys[0])
        for identity, key in [("second-receiver", self.keys[0]), ("first-receiver", self.keys[1])]:
            with self.assertRaises(pair.q.QueueError):
                pair.bind_receiver(src, "first", identity, key)
        with self.assertRaises(pair.q.QueueError):
            pair.read_admission(self.queue, {}, self.controls)

    @patch.object(pair.q, "git", return_value="fixture")
    def test_stale_controls_overlap_and_implementation_drift(self, git):
        rev = self.records()
        self.write(pair.PAIR_FILES[-1], {"changed": True})
        with self.assertRaises(pair.q.QueueError):
            pair.read_admission(self.queue, rev, self.controls)
        self.write(pair.PAIR_FILES[-1], {})
        with self.assertRaises(pair.q.QueueError):
            pair.read_admission(self.queue, rev, dict(self.controls, executions={}))
        self.source["slots"]["second"]["people"][0] = "a"
        with self.assertRaises(pair.q.QueueError):
            pair.read_admission(self.queue, self.records(), self.controls)
        self.queue.now.return_value = self.source["expires_at"]
        with self.assertRaises(pair.q.QueueError):
            pair.check_controls(self.queue, self.source, self.controls)
