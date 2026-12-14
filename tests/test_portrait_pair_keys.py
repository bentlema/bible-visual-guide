import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from portrait_queue import BASE, LEDGER, MANIFEST, REVIEW, PortraitQueue, q
from portrait_pair_admission import ENVELOPE, SCOPE
from portrait_pair_keys import build
from PIL import Image


class PairKeys(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name) / "repo"
        self.root.mkdir()
        self.queue = PortraitQueue(self.root)
        self.git("init", "-q")
        self.git("config", "user.name", "Fixture")
        self.git("config", "user.email", "test@example.invalid")
        self.entry = dict(name="Levi", reference="Genesis 29:34", profile_record_sha256="a" * 64)
        for k in ("prompt", "profile"):
            self.entry[k] = self.write(BASE / k, b"fixture")
        source = self.write(BASE / "incidents/source.json", dict(kind=SCOPE, session="session",
            slots={"first": {"execution": "first-session", "people": ["levi"]}}))
        review = self.write(BASE / "incidents/review.json", dict(scope=SCOPE, decision="verified", source=source))
        self.write(ENVELOPE, dict(source_record=source, review_record=review))
        self.ledger = dict(manifest=self.write(MANIFEST, {}), review=self.write(REVIEW, {}), assignments={})
        self.write(LEDGER, self.ledger)
        parent = self.commit()
        self.row = dict(id="a"*32, attempt="b"*32, dispatch="c"*32, worker="first", session="session",
                        state="dispatched", execution_kind="two-worker-trial", assigned_from=parent,
                        admission=source, parameters={"prompt":"fixture","transparent_background":False},
                        **{k:self.entry[k] for k in ("profile","prompt","profile_record_sha256")})
        self.ledger["assignments"]["levi"] = self.row
        self.write(LEDGER, self.ledger)
        charge = self.commit()
        path = BASE / "originals/levi.png"
        (self.root / path).parent.mkdir()
        Image.new("RGB", (510, 300), "#418731").save(self.root / path)
        self.row.update(state="saved", dispatch_head=charge, image=q.image_info(self.root / path),
                        original=self.queue.pin(path))
        self.receipt_path = BASE / "receipts" / ("levi-" + self.row["attempt"] + ".json")

    def git(self, *args):
        return subprocess.check_output(["git","-C",str(self.root),*args], text=True).strip()

    def write(self, path, value):
        dest = self.root / path
        dest.parent.mkdir(exist_ok=True, parents=True)
        dest.write_bytes(value if isinstance(value, bytes) else json.dumps(value).encode())
        return self.queue.pin(path)

    def commit(self):
        self.git("add",".")
        self.git("commit","-qm","fixture")
        return self.git("rev-parse","HEAD")

    def build(self):
        self.row["receipt"] = self.write(self.receipt_path, {"person_id":"levi", **self.row})
        self.write(LEDGER,self.ledger)
        target = self.root.parent / "test-batch"
        with patch.object(PortraitQueue, "manifest", return_value={"levi": self.entry}):
            return build(self.root, self.commit(), target, ["levi"])

    def test_native_grid_and_receipt(self):
        result = self.build()
        person = result["people"][0]
        self.assertEqual(person["original"], self.row["original"])
        self.assertEqual(person["receipt"], self.row["receipt"])
        self.assertEqual((person["width"], person["height"]), (510,300))
        self.assertEqual(result["comparison_key"]["width"],510)

    def test_changed_charge_identity(self):
        self.row["dispatch"] = "e"*32
        with self.assertRaisesRegex(q.QueueError,"Pair charge differs"):
            self.build()
