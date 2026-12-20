"""Exercise the packet's finite admission and exact-byte save in an isolated Git repo."""
import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

from PIL import Image


ROOT = Path(__file__).resolve().parents[1]
SCOPE = "20261217-numbers-gamaliel-ocran"
RECOVERY_SCOPE = "20261217-numbers-eliasaph-abihail"
HELD = ("zuriel-son-of-abihail", "abihail-father-of-zuriel")
REPLACEMENT_SCOPE = "20261220-numbers-zuriel-abihail-replacement"
SUCCESSOR_SCOPE = "20261220-numbers-successor"
SUCCESSOR_IDS = [
    "unnamed-deceased-man-passover", "hobab-son-of-raguel", "eldad", "medad",
    "young-man-who-reported-prophesying", "ethiopian-wife-of-moses",
    "sabbath-stick-gatherer", "shammua-son-of-zaccur",
]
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

    def invoke(self, *args, success=True, scope=SCOPE):
        result = subprocess.run([sys.executable, str(CLI), "--scope", scope, *args],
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

    def write_json(self, path, data):
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(data, indent=2) + "\n")

    def saved_fixture(self, base, person, index):
        charge_path = base / "charges" / (person + ".json")
        charge = json.loads(charge_path.read_bytes())
        original = base / "originals" / (person + ".png")
        original.parent.mkdir(parents=True, exist_ok=True)
        Image.new("RGB", (2, 2), (index, 34, 56)).save(original)
        self.write_json(base / "receipts" / (person + ".json"), {
            "person_id": person, "profile_version": 1,
            "dispatch_id": charge["dispatch_id"], "owner_review": "pending",
            "saved_at": "2000-01-01T00:00:00+00:00",
            "charge_sha256": hashlib.sha256(charge_path.read_bytes()).hexdigest(),
            "original": {"path": str(original.relative_to(self.root)),
                         "bytes": original.stat().st_size,
                         "sha256": hashlib.sha256(original.read_bytes()).hexdigest()},
        })

    def prepare_recovery_successor(self):
        # Reuse the real published charge records, including the two exact
        # pinned holds. Synthetic fixture pixels stand in for the saved six.
        recovery = BASE.parent / RECOVERY_SCOPE
        for scope in (SCOPE, RECOVERY_SCOPE):
            base = BASE.parent / scope
            shutil.copytree(ROOT / base / "charges", self.root / base / "charges")
            for index, path in enumerate(sorted((self.root / base / "charges").glob("*.json"))):
                if path.stem not in HELD:
                    self.saved_fixture(self.root / base, path.stem, index)
        for suffix in (".json", "-inputs.json"):
            path = DOCS / (RECOVERY_SCOPE + suffix)
            shutil.copyfile(ROOT / path, self.root / path)
        shutil.copyfile(ROOT / recovery / "review.json", self.root / recovery / "review.json")
        registry_path = Path("art-direction/character-registry/numbers-v1.json")
        registry = json.loads((self.root / registry_path).read_bytes())["people"]
        registry_blob = self.git("hash-object", str(registry_path))
        auth = DOCS / (SUCCESSOR_SCOPE + ".json")
        inputs = DOCS / (SUCCESSOR_SCOPE + "-inputs.json")
        self.write_json(self.root / auth, {
            "id": SUCCESSOR_SCOPE, "owner_message_id": "Sentinel_2c50552f8ef08191a4c52e96296f3971",
            "max_calls": 8, "per_person": 1,
            "batch": [{"book": "numbers", "registry": str(registry_path), "ids": SUCCESSOR_IDS}],
        })
        self.write_json(self.root / inputs, {
            "scope": SUCCESSOR_SCOPE, "groups": [[dict(
                person_id=p, registry=str(registry_path), registry_blob=registry_blob,
                profile_pointer=f"/people/{p}/profile", name=registry[p]["name"],
                reference=registry[p]["anchors"][0], prompt="Synthetic test prompt",
            ) for p in SUCCESSOR_IDS]],
        })
        self.write_json(self.root / BASE.parent / SUCCESSOR_SCOPE / "review.json", dict(
            scope=SUCCESSOR_SCOPE, decision="approved", reviewer="fixture",
            authorization_blob=self.git("hash-object", str(auth)),
            inputs_blob=self.git("hash-object", str(inputs)),
            adapter_sha256=hashlib.sha256((self.root / CLI).read_bytes()).hexdigest(),
            legacy_adapter_sha256=hashlib.sha256((self.root / LEGACY).read_bytes()).hexdigest(),
        ))
        self.git("add", ".")
        self.git("commit", "-qm", "prior packet fixtures and successor")
        return self.root / recovery

    def test_successor_with_two_recovery_holds(self):
        recovery = self.prepare_recovery_successor()
        before = {p: p.read_bytes() for p in recovery.rglob("*") if p.is_file()}
        status = self.invoke("status", scope=RECOVERY_SCOPE)
        self.assertEqual(status.count(" saved"), 6)
        for person in HELD:
            self.assertIn(person + " recovery-hold", status)
            self.invoke("charge", person, scope=RECOVERY_SCOPE, success=False)
            self.invoke("charge", person, scope=SUCCESSOR_SCOPE, success=False)
        self.invoke("charge", SUCCESSOR_IDS[1], scope=SUCCESSOR_SCOPE, success=False)
        for person in SUCCESSOR_IDS:
            self.invoke("charge", person, scope=SUCCESSOR_SCOPE)
        self.invoke("charge", SUCCESSOR_IDS[-1], scope=SUCCESSOR_SCOPE, success=False)
        self.assertEqual(before, {p: p.read_bytes() for p in recovery.rglob("*") if p.is_file()})
        self.assertEqual(self.invoke("status", scope=RECOVERY_SCOPE), status)

    def test_recovery_exception_requires_exact_charges_and_six_saves(self):
        recovery = self.prepare_recovery_successor()
        first = SUCCESSOR_IDS[0]
        charge = recovery / "charges" / (HELD[0] + ".json")
        original_charge = charge.read_bytes()
        charge.unlink()
        self.invoke("charge", first, scope=SUCCESSOR_SCOPE, success=False)
        charge.write_bytes(original_charge + b" ")
        self.invoke("charge", first, scope=SUCCESSOR_SCOPE, success=False)
        charge.write_bytes(original_charge)
        authorization = self.root / DOCS / (RECOVERY_SCOPE + ".json")
        original_authorization = authorization.read_bytes()
        authorization.write_bytes(original_authorization + b" ")
        self.invoke("charge", first, scope=SUCCESSOR_SCOPE, success=False)
        authorization.write_bytes(original_authorization)
        receipt = recovery / "receipts" / "lael.json"
        original_receipt = receipt.read_bytes()
        receipt.unlink()
        self.invoke("charge", first, scope=SUCCESSOR_SCOPE, success=False)
        receipt.write_bytes(original_receipt)
        image = recovery / "originals" / "lael.png"
        image.write_bytes(image.read_bytes() + b"changed")
        self.invoke("charge", first, scope=SUCCESSOR_SCOPE, success=False)
        self.assertFalse((self.root / BASE.parent / SUCCESSOR_SCOPE / "charges").exists())

    def test_other_unfinished_packet_still_blocks_and_late_recovery_works(self):
        recovery = self.prepare_recovery_successor()
        ids = json.loads((self.root / DOCS / (RECOVERY_SCOPE + ".json")).read_bytes())["batch"][0]["ids"]
        key_builder = ROOT / "scripts/new_book_portrait_keys.py"

        def review_packet(people, success):
            result = subprocess.run([
                sys.executable, str(key_builder), "--scope", RECOVERY_SCOPE,
                "--batch", RECOVERY_SCOPE, "--source", self.git("rev-parse", "HEAD"), *people,
            ], cwd=self.root, capture_output=True, text=True)
            self.assertEqual(result.returncode == 0, success, result.stderr)
            return result.stderr

        self.assertIn("Use the full eight-person packet", review_packet(ids[:-2], False))
        self.assertIn("FileNotFoundError", review_packet(ids, False))
        other_receipt = self.root / BASE / "receipts" / (self.ids[0] + ".json")
        original_receipt = other_receipt.read_bytes()
        other_receipt.unlink()
        self.invoke("charge", SUCCESSOR_IDS[0], scope=SUCCESSOR_SCOPE, success=False)
        other_receipt.write_bytes(original_receipt)
        self.invoke("charge", SUCCESSOR_IDS[0], scope=SUCCESSOR_SCOPE)
        for index, person in enumerate(HELD):
            source = self.root / (person + ".png")
            Image.new("RGB", (2, 2), (100 + index, 34, 56)).save(source)
            self.invoke("save", person, str(source), self.git("rev-parse", "HEAD"), scope=RECOVERY_SCOPE)
            self.assertIn(person + " saved", self.invoke("status", scope=RECOVERY_SCOPE))
            self.invoke("charge", SUCCESSOR_IDS[index + 1], scope=SUCCESSOR_SCOPE)
        self.assertEqual(self.invoke("status", scope=RECOVERY_SCOPE).count(" saved"), 8)
        self.git("add", str(recovery.relative_to(self.root)))
        self.git("commit", "-qm", "recover both original outputs")
        review_packet(ids, True)
        review = self.root / BASE.parent / "keys" / RECOVERY_SCOPE / "receipt.json"
        self.assertEqual([row["person_id"] for row in json.loads(review.read_bytes())["members"]], ids)

    def prepare_replacements(self):
        recovery = self.prepare_recovery_successor()
        authorization = DOCS / (REPLACEMENT_SCOPE + ".json")
        shutil.copyfile(ROOT / authorization, self.root / authorization)
        self.write_json(recovery / "replacements" / "review.json", dict(
            scope=REPLACEMENT_SCOPE, decision="approved", reviewer="fixture",
            authorization_blob=self.git("hash-object", str(authorization)),
            inputs_blob=self.git("hash-object", str(DOCS / (RECOVERY_SCOPE + "-inputs.json"))),
            adapter_sha256=hashlib.sha256((self.root / CLI).read_bytes()).hexdigest(),
            legacy_adapter_sha256=hashlib.sha256((self.root / LEGACY).read_bytes()).hexdigest(),
        ))
        self.git("add", ".")
        self.git("commit", "-qm", "authorize replacements")
        return recovery

    def test_one_replacement_each_and_full_review_preserving_late_original(self):
        recovery = self.prepare_replacements()
        replacement = recovery / "replacements"
        # The previous fixture commit introduced the initial charges.
        initial_commit = self.git("rev-parse", "HEAD~1")
        before = {p: p.read_bytes() for p in recovery.rglob("*") if p.is_file()}
        self.invoke("replacement-charge", "lael", scope=RECOVERY_SCOPE, success=False)
        self.invoke("replacement-charge", HELD[0], scope=RECOVERY_SCOPE)
        self.invoke("replacement-charge", HELD[0], scope=RECOVERY_SCOPE, success=False)
        self.invoke("charge", SUCCESSOR_IDS[0], scope=SUCCESSOR_SCOPE)
        self.invoke("replacement-charge", HELD[1], scope=RECOVERY_SCOPE)
        self.git("add", str(replacement.relative_to(self.root)))
        self.git("commit", "-qm", "pin two distinct replacement charges")
        charge_commit = self.git("rev-parse", "HEAD")
        for index, person in enumerate(HELD):
            charged = json.loads((replacement / "charges" / (person + ".json")).read_bytes())
            initial = json.loads((recovery / "charges" / (person + ".json")).read_bytes())
            self.assertEqual(charged["replaces_dispatch_id"], initial["dispatch_id"])
            self.assertNotEqual(charged["dispatch_id"], initial["dispatch_id"])
            source = self.root / (person + "-replacement.png")
            Image.new("RGB", (80, 100), (150 + index, 34, 56)).save(source)
            self.invoke("replacement-save", person, str(source), charge_commit, scope=RECOVERY_SCOPE)
            self.invoke("replacement-save", person, str(source), charge_commit, scope=RECOVERY_SCOPE, success=False)
        # A late old original is stored under the old dispatch without changing selection.
        late = self.root / "zuriel-late.png"
        Image.new("RGB", (80, 100), (200, 34, 56)).save(late)
        self.invoke("save", HELD[0], str(late), initial_commit, scope=RECOVERY_SCOPE)
        self.assertEqual(self.invoke("status", scope=RECOVERY_SCOPE).count(" saved"), 8)
        for path, data in before.items():
            self.assertEqual(path.read_bytes(), data)
        self.git("add", str(recovery.relative_to(self.root)))
        self.git("commit", "-qm", "save both replacements and historical old return")
        ids = json.loads((self.root / DOCS / (RECOVERY_SCOPE + ".json")).read_bytes())["batch"][0]["ids"]
        command = [sys.executable, str(ROOT / "scripts/new_book_portrait_keys.py"), "--scope", RECOVERY_SCOPE,
                   "--batch", RECOVERY_SCOPE, "--source", self.git("rev-parse", "HEAD")]
        self.assertNotEqual(subprocess.run(command + ids[:-1], cwd=self.root, capture_output=True).returncode, 0)
        result = subprocess.run(command + ids, cwd=self.root, capture_output=True, text=True)
        self.assertEqual(result.returncode, 0, result.stderr)
        review = json.loads((self.root / BASE.parent / "keys" / RECOVERY_SCOPE / "receipt.json").read_bytes())
        self.assertEqual([row["person_id"] for row in review["members"]], ids)
        for row in review["members"][-2:]:
            self.assertIn("/replacements/receipts/", row["receipt"]["path"])
        # Throughput counts three verified returns but only two distinct people.
        sys.path.insert(0, str(ROOT / "scripts"))
        from portrait_throughput import report
        result = report(self.root, datetime.now(timezone.utc))
        self.assertEqual(result["originals"]["last_24_hours"], 3)
        self.assertEqual(result["distinct_identities_last_24_hours"], 2)

    def test_original_recovery_before_dispatch_cancels_replacement(self):
        recovery = self.prepare_replacements()
        source = self.root / "early-recovery.png"
        Image.new("RGB", (80, 100), (220, 34, 56)).save(source)
        self.invoke("save", HELD[0], str(source), self.git("rev-parse", "HEAD~1"), scope=RECOVERY_SCOPE)
        self.invoke("replacement-charge", HELD[0], scope=RECOVERY_SCOPE, success=False)
        self.invoke("replacement-charge", HELD[1], scope=RECOVERY_SCOPE)
        self.assertFalse((recovery / "replacements" / "charges" / (HELD[0] + ".json")).exists())

    def test_replacement_requires_pinned_authorization_and_review(self):
        recovery = self.prepare_replacements()
        path = self.root / DOCS / (REPLACEMENT_SCOPE + ".json")
        auth = path.read_bytes()
        path.write_bytes(auth + b" ")
        self.invoke("replacement-charge", HELD[0], scope=RECOVERY_SCOPE, success=False)
        path.write_bytes(auth)
        review = recovery / "replacements" / "review.json"
        record = json.loads(review.read_bytes())
        record["adapter_sha256"] = "0" * 64
        self.write_json(review, record)
        self.invoke("replacement-charge", HELD[0], scope=RECOVERY_SCOPE, success=False)
        self.assertFalse((recovery / "replacements" / "charges").exists())
