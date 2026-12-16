"""Check the book inventory against the pinned KJV and earlier stable identities."""
import hashlib
import json
from collections import defaultdict
from pathlib import Path
import unittest


ROOT = Path(__file__).resolve().parents[1]
REGISTRY = ROOT / "art-direction/character-registry"


class BookInventoryTests(unittest.TestCase):
    def test_written_inventory(self):
        source = ROOT / "source/data/TEXT-PCE.txt"
        raw = source.read_bytes()
        digest = hashlib.sha256(raw).hexdigest()
        self.assertEqual(digest, (source.parent / "TEXT-PCE.sha256").read_text().split()[0])
        verses = defaultdict(list)
        for line in raw.decode("cp1252").splitlines():
            fields = line.split(" ", 2)
            if len(fields) == 3 and ":" in fields[1]:
                chapter, verse = map(int, fields[1].split(":"))
                verses[fields[0], chapter].append(verse)

        claims = json.loads((REGISTRY / "identity-claims-v1.json").read_text())
        claim_ids = {claim["id"] for claim in claims["claims"]}
        origins = {}
        for book, code in (("Genesis", "Ge"), ("Exodus", "Ex"), ("Leviticus", "Le"),
                           ("Numbers", "Nu"), ("Deuteronomy", "De")):
            path = REGISTRY / f"{book.lower()}-v1.json"
            if not path.exists():
                continue
            data = json.loads(path.read_text())
            if book in ("Genesis", "Exodus"):
                for key in data["people"]:
                    origins.setdefault(key, path.name)
                continue
            with self.subTest(book=book):
                self.assertEqual(data["source"]["sha256"], digest)
                self.assertEqual(data["source"]["path"], str(source.relative_to(ROOT)))
                total = sum(len(v) for (b, _), v in verses.items() if b == code)
                self.assertEqual(data["source"]["verses"], total)
                last = data["coverage"]["through_chapter"]
                self.assertEqual(set(map(int, data["chapters"])), set(range(1, last + 1)))
                if data["coverage"]["status"] == "complete":
                    self.assertEqual(last, max(ch for b, ch in verses if b == code))
                else:
                    self.assertEqual(data["coverage"]["next_chapter"], last + 1)
                scanned = set()
                for chapter, item in data["chapters"].items():
                    actual = verses[code, int(chapter)]
                    self.assertEqual(actual, list(range(1, item["verses"] + 1)))
                    self.assertTrue(item["review"].strip())
                    scanned.update(f"{book} {chapter}:{verse}" for verse in actual)
                for note in data["identity_notes"]:
                    if "claim_id" in note:
                        self.assertIn(note["claim_id"], claim_ids)
                for key, person in data["people"].items():
                    with self.subTest(person=key):
                        self.assertTrue(person["anchors"])
                        self.assertLessEqual(set(person["anchors"]), scanned)
                        if key in origins:
                            self.assertEqual(person["profile_ref"], f"{origins[key]}#/people/{key}")
                            self.assertNotIn("profile", person)
                        else:
                            self.assertNotIn("profile_ref", person)
                            self.assertTrue(person["profile"]["appearance_is_artistic_inference"])
                            origins[key] = path.name
