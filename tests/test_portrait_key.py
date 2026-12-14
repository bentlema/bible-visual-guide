"""Exercise key publication using a real saved row from the isolated portrait ledger fixture."""
import importlib.util
import copy
import json
from pathlib import Path
import shutil
import sys
import unittest
from unittest.mock import patch

import test_portrait_queue as fixture

SCRIPT = Path(__file__).resolve().parents[1] / "scripts/portrait_key.py"
sys.path.insert(0, str(SCRIPT.parent))
SPEC = importlib.util.spec_from_file_location("portrait_key", SCRIPT)
key = importlib.util.module_from_spec(SPEC)
with patch.dict(sys.modules, {"portrait_queue": fixture.module}):
    SPEC.loader.exec_module(key)
try:
    from PIL import Image, ImageFont
    ImageFont.load_default(size=16)
except (ImportError, TypeError):
    Image = None


@unittest.skipUnless(Image, "Rendered comparison tests require Pillow >= 10.1")
class PortraitKeyTests(unittest.TestCase):
    def setUp(self):
        self.f = fixture.PortraitQueueTests()
        self.f.setUp()
        self.addCleanup(self.f.doCleanups)
        self.f.assign()
        self.f.op("claim")
        self.f.op("begin")
        dispatch = self.f.op("authorize")["dispatch"]
        self.f.op("verify-dispatch", dispatch=dispatch)
        original = self.f.tmp / "staged" / "test.png"
        Image.new("RGB", (64, 80), "#a32b4e").save(original)
        self.row = self.f.op("record", dispatch=dispatch, original=original)

    def build(self, batch="trial"):
        return key.build(self.f.ledger, batch, ["seth"])

    def test_saved_original_labels_and_deterministic_complete_receipt(self):
        ledger = (self.f.root / key.LEDGER).read_bytes()
        target = self.build()
        receipt = json.loads((target / "receipt.json").read_bytes())
        page = receipt["pages"][0]
        self.assertEqual(page["members"][0]["receipt"], self.row["receipt"])
        img = Image.open(target / page["file"])
        self.addCleanup(img.close)
        self.assertEqual(img.size, (330, 430))
        self.assertEqual(img.getpixel((165, 180)), (163, 43, 78))
        self.assertGreater(len(img.crop((0, 371, 330, 430)).getcolors()), 1)
        self.assertIn("Genesis 4:25", (target / "README.md").read_text())
        first = {p.name: p.read_bytes() for p in target.iterdir()}
        with self.assertRaises(key.q.QueueError):
            self.build()
        shutil.rmtree(target)
        self.assertEqual(first, {p.name: p.read_bytes() for p in self.build().iterdir()})
        self.assertEqual(ledger, (self.f.root / key.LEDGER).read_bytes())

    def test_refuses_changed_receipt_original_path_and_unfinished_record(self):
        for batch in ("../outside", "/absolute"):
            with self.assertRaises(key.q.QueueError):
                self.build(batch)
        ledger_path = self.f.root / key.LEDGER
        ledger = json.loads(ledger_path.read_bytes())
        ledger["assignments"]["seth"]["state"] = "dispatched"
        self.f.put(key.LEDGER, ledger)
        with self.assertRaises(key.q.QueueError):
            self.build()
        ledger["assignments"]["seth"]["state"] = "saved"
        self.f.put(key.LEDGER, ledger)
        original = self.f.root / self.row["original"]["path"]
        saved = original.read_bytes()
        original.write_bytes(saved + b"changed")
        with self.assertRaises(key.q.QueueError):
            self.build()
        original.write_bytes(saved)
        receipt = self.f.root / self.row["receipt"]["path"]
        receipt.write_bytes(receipt.read_bytes() + b" ")
        with self.assertRaises(key.q.QueueError):
            self.build()
        self.assertFalse((self.f.root / key.BASE / "keys" / "trial").exists())

    def test_independent_batch_key_uses_attempt_and_pending_original(self):
        import jacob_trial as trial
        path = trial.BATCH_ROOT / "next-001" / "admission.json"
        source = {"kind": trial.BATCH_SCOPE, "author": "bentlema", "source_url": "https://example.invalid/source",
                  "session": "foreground-session", "batch_id": "next-001", "people": ["seth"], "max_calls": 5}
        source_path, review_path = path.with_suffix(".source.json"), path.with_suffix(".review.json")
        self.f.put(source_path, source)
        self.f.put(review_path, {"scope": trial.BATCH_SCOPE, "source": self.f.ledger.pin(source_path),
                                "reviewer": "independent", "decision": "verified",
                                "review_url": "https://example.invalid/review"})
        self.f.put(path, {"source_record": self.f.ledger.pin(source_path),
                          "review_record": self.f.ledger.pin(review_path)})
        row = copy.deepcopy(self.row)
        row.pop("run")
        row.update(worker="foreground", execution_kind="independent-portrait-batch",
                   session=source["session"], admission=self.f.ledger.pin(path))
        receipt_path = key.BASE / "receipts" / ("seth-" + row["attempt"] + ".json")
        receipt = {k: v for k, v in row.items() if k != "receipt"}
        self.f.put(receipt_path, {**receipt, "person_id": "seth", "parameters": self.f.evidence["parameters"]})
        row["receipt"] = self.f.ledger.pin(receipt_path)
        manifest = self.f.ledger.manifest()
        # The fixture creates new reviewed records without publishing; mock only the Git presence lookup.
        with patch.object(trial.q, "git", return_value=""):
            member = key.verified_member(self.f.ledger, "seth", manifest, {"seth": row})
            self.assertEqual(member["original"], self.row["original"])
            self.assertEqual(member["execution_kind"], "independent-portrait-batch")
            self.assertEqual(row["owner_review"], "pending")
            with self.assertRaises(key.q.QueueError):
                key.verified_member(self.f.ledger, "seth", manifest, {"seth": {**row, "session": "other"}})
