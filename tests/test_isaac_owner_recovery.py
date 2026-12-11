import json
from pathlib import Path
from tempfile import TemporaryDirectory
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import import_isaac_recovery as recovery
sys.path.pop(0)


class IsaacRecoveryTests(unittest.TestCase):
    def setUp(self):
        self.queue = recovery.PortraitQueue(ROOT)
        self.png = self.queue.file(recovery.ORIGINAL).read_bytes()
        self.owner = self.queue.file(recovery.OWNER).read_bytes()

    def test_import_is_idempotent_and_preserves_accounting(self):
        ledger = self.queue.file(recovery.LEDGER)
        narrative = self.queue.file("production/queue.json")
        before = (ledger.read_bytes(), narrative.read_bytes())
        files = recovery.recovery_files(self.queue, self.png, self.owner)
        with TemporaryDirectory() as tmp:
            target = recovery.PortraitQueue(tmp)
            recovery.apply(target, files)
            recovery.apply(target, files)
            recovery.apply(target, files, verify=True)
        self.assertEqual((ledger.read_bytes(), narrative.read_bytes()), before)

    def test_original_and_owner_substitution_rejected(self):
        for png, owner in [(self.png[:-1], self.owner), (self.png, self.owner + b" ")]:
            with self.assertRaises(recovery.q.QueueError):
                recovery.recovery_files(self.queue, png, owner)

    def test_changed_spent_row_or_incident_rejected(self):
        with TemporaryDirectory() as tmp:
            queue = recovery.PortraitQueue(tmp)
            for path in [recovery.REVIEW, recovery.LEDGER]:
                queue.file(path).parent.mkdir(parents=True, exist_ok=True)
                queue.file(path).write_bytes(self.queue.file(path).read_bytes())
            ledger = json.loads(queue.file(recovery.LEDGER).read_bytes())
            incident = ledger["assignments"]["isaac"]["incident"]["path"]
            queue.file(incident).parent.mkdir(parents=True)
            queue.file(incident).write_text("{}")
            with self.assertRaisesRegex(recovery.q.QueueError, "incident"):
                recovery.recovery_files(queue, self.png, self.owner)
            ledger["assignments"]["isaac"]["reserved_at"] = "changed"
            queue.file(recovery.LEDGER).write_text(json.dumps(ledger))
            with self.assertRaisesRegex(recovery.q.QueueError, "Spent Isaac"):
                recovery.recovery_files(queue, self.png, self.owner)

    def test_conflicting_destination_blocks_whole_import(self):
        with TemporaryDirectory() as tmp:
            queue = recovery.PortraitQueue(tmp)
            queue.file("late").write_bytes(b"other")
            with self.assertRaises(recovery.q.QueueError):
                recovery.apply(queue, {"first": b"first", "late": b"expected"})
            self.assertFalse(queue.file("first").exists())
            self.assertEqual(queue.file("late").read_bytes(), b"other")
