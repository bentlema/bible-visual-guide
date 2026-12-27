"""Check the book inventory against the pinned KJV and earlier stable identities."""
import hashlib
import json
from collections import defaultdict
from pathlib import Path
import unittest

from scripts.portrait_targets import targets, reviewed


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
        books = targets()
        expected = {b["token"] + "-v1.json" for b in books}
        for path in REGISTRY.glob("*-v1.json"):
            if "book" in json.loads(path.read_text()):
                self.assertIn(path.name, expected)
        for target in books:
            book, code = target["name"], target["code"]
            path = REGISTRY / (target["token"] + "-v1.json")
            data = json.loads(path.read_text()) if path.exists() else None
            counts = {ch: len(v) for (b, ch), v in verses.items() if b == code}
            reviewed(target, data, counts)
            if data is None:
                continue
            self.assertLessEqual(path.stat().st_size, 512 * 1024, "Publisher file limit")
            if book in ("Genesis", "Exodus"):
                for key in data["people"]:
                    origins.setdefault(key, path.name)
                continue
            with self.subTest(book=book):
                scanned = set()
                for chapter, item in data["chapters"].items():
                    actual = verses[code, int(chapter)]
                    self.assertEqual(actual, list(range(1, item["verses"] + 1)))
                    self.assertTrue(item["review"].strip())
                    scanned.update(f"{book} {chapter}:{verse}" for verse in actual)
                for note in data["identity_notes"]:
                    own = {a for a in note.get("references", []) if a.startswith(book + " ")}
                    self.assertLessEqual(own, scanned)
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
                            self.assertLessEqual(len(key + "-key"), 120)
                            self.assertTrue(person["profile"]["appearance_is_artistic_inference"])
                            origins[key] = path.name
