"""Exercise the packet's finite admission and exact-byte save in an isolated Git repo."""
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

from PIL import Image


ROOT = Path(__file__).resolve().parents[1]
SCOPE = "20261217-numbers-gamaliel-ocran"
DOCS = Path("docs/portrait-authorizations")
BASE = Path("production/portraits") / SCOPE
CLI = Path("scripts/numbers_packet.py")
LEGACY = Path("scripts/new_book_portraits.py")


class NumbersPacketTest(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        files = [CLI, LEGACY, DOCS / (SCOPE + ".json"), DOCS / (SCOPE + "-inputs.json"),
                 Path("art-direction/character-registry/numbers-v1.json"),
                 Path("production/portraits/ledger.json")]
        for path in files:
            (self.root / path).parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(ROOT / path, self.root / path)
        old = Path("production/portraits/20261215-leviticus-numbers-first-15/charges")
        shutil.copytree(ROOT / old, self.root / old)
        self.git("init", "-q")
        self.git("config", "user.email", "test@example.invalid")
        self.git("config", "user.name", "Test")
        self.ids = json.loads((self.root / files[2]).read_bytes())["batch"][0]["ids"]
        self.review = self.root / BASE / "review.json"
        self.review.parent.mkdir(parents=True)
        self.review.write_text(json.dumps(dict(
            scope=SCOPE, decision="approved", reviewer="fixture",
            authorization_blob=self.git("hash-object", str(files[2])),
            inputs_blob=self.git("hash-object", str(files[3])),
            adapter_sha256=hashlib.sha256((self.root / CLI).read_bytes()).hexdigest(),
            legacy_adapter_sha256=hashlib.sha256((self.root / LEGACY).read_bytes()).hexdigest(),
        )))
        self.git("add", ".")
        self.git("commit", "-qm", "fixture")

    def git(self, *args):
        return subprocess.check_output(["git", *args], cwd=self.root, text=True).strip()

    def invoke(self, *args, success=True):
        result = subprocess.run([sys.executable, str(CLI), "--scope", SCOPE, *args],
                                cwd=self.root, capture_output=True, text=True)
        self.assertEqual(result.returncode == 0, success, result.stderr)
        return result.stdout

    def test_charge_order_finite_and_exact_original(self):
        first = self.ids[0]
        self.invoke("charge", self.ids[1], success=False)
        self.invoke("charge", first)
        self.invoke("charge", first, success=False)
        self.git("add", str(BASE / "charges"))
        self.git("commit", "-qm", "first charge")
        commit = self.git("rev-parse", "HEAD")
        original = self.root / "synthetic.png"
        Image.new("RGB", (2, 2), (12, 34, 56)).save(original)
        self.invoke("save", first, str(original), commit)
        self.assertEqual(original.read_bytes(), (self.root / BASE / "originals" / (first + ".png")).read_bytes())
        self.assertIn(first + " saved", self.invoke("status"))
        self.invoke("save", first, str(original), commit, success=False)
        for person in self.ids[1:]:
            self.invoke("charge", person)
        self.invoke("charge", "eliasaph-son-of-deuel", success=False)
        self.invoke("charge", self.ids[-1], success=False)

    def test_foreign_charge_and_stale_review(self):
        existing = self.root / "production/portraits/other/charges" / (self.ids[0] + ".json")
        existing.parent.mkdir(parents=True)
        existing.write_text("{}")
        self.invoke("charge", self.ids[0], success=False)
        existing.unlink()
        review = json.loads(self.review.read_bytes())
        review["inputs_blob"] = "0" * 40
        self.review.write_text(json.dumps(review))
        self.invoke("charge", self.ids[0], success=False)
        self.assertFalse((self.root / BASE / "charges").exists())
