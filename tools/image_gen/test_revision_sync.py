import copy
import json
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import revision_sync as sync
from test_portrait_selection import family
from portrait_selection import resolve


class Source:
    def __init__(self):
        self.files = {}
        self.docs = {}
        self.ledger = {}
        self.heads = {}
        self.rows = family()
        self.entries = []
        for row in self.rows:
            person = row["id"].split("/")[1]
            job = f"visual-bible/{person}-adult/v001"
            original = dict(key=f"final/{job}/image.png", version="base",
                            bytes=21, sha256="a"*64)
            self.ledger["job#" + job] = dict(job=job, person_id=person, stage="recorded",
                                              artifacts=dict(final=original))
            self.entries.append(self.add(row["id"], 2, original))
        self.save()

    def add(self, person, revision, previous):
        asset = f"{person}/portraits/adult/primary/v{revision:03d}"
        key = sync.PREFIX + asset.replace("/portraits/", "/") + "/image.png"
        image = dict(key=key, version="pin", bytes=25, sha256=str(revision)*64, mime="image/png")
        self.files[key] = ("pin", 25)
        self.heads[key] = copy.copy(image)
        return dict(asset_id=asset, decision="approve", predecessor=previous, original=image)

    def save(self):
        doc = dict(schema=1, project="visual-bible", owner="Mark Bentley", decision="approve",
                   portraits=self.entries, publication_authorized=False, existing_references="unchanged")
        key = sync.PREFIX + "judges/fixture.json"
        self.docs[key] = json.dumps(doc).encode()
        self.files[key] = ("doc", len(self.docs[key]))

    def scan(self):
        return self.files.copy()

    def read(self, key, version):
        return self.docs[key]

    def head(self, key, version):
        return self.heads[key]

    def get(self, pk):
        return self.ledger.get(pk)


class Discovery(unittest.TestCase):
    def test_next_revision_and_replay(self):
        src = Source()
        src.entries.insert(0, src.add("judges/samson", 3, src.entries[1]["original"]))
        src.save()
        sync.refresh(src.rows, src, ())
        first = copy.deepcopy(src.rows)
        sync.refresh(src.rows, src, ())
        self.assertEqual(first, src.rows)
        self.assertEqual(resolve(src.rows[1], "adult", "primary")["version"], "v003")
        pin = src.rows[1]["frontal"]["based_on"]
        self.assertEqual(resolve(src.rows[1], "adult", "primary", pin)["decision"], "escalated")

    def test_reject_incomplete_or_untrusted_changes_atomically(self):
        for failure in ("hold", "missing", "changed", "wrong", "orphan", "conflict", "duplicate"):
            with self.subTest(failure=failure):
                src = Source()
                before = copy.deepcopy(src.rows)
                last = src.entries[-1]
                if failure == "hold":
                    src.ledger["hold#visual-bible#samson"] = {"held": True}
                if failure == "missing":
                    del src.files[last["original"]["key"]]
                if failure == "changed":
                    last["original"]["sha256"] = "0"*64
                if failure == "wrong":
                    last["decision"] = "pending"
                if failure == "orphan":
                    last["predecessor"] = dict(last["predecessor"], version="wrong")
                if failure == "conflict":
                    src.ledger["job#visual-bible/samson-adult/v002"] = {"pk": "occupied"}
                if failure == "duplicate":
                    src.entries.append(last)
                src.save()
                with self.assertRaises(ValueError):
                    sync.refresh(src.rows, src, ())
                self.assertEqual(before, src.rows)

    def test_private_refresh_is_atomic(self):
        import inventory_refresh
        from tempfile import TemporaryDirectory
        from unittest.mock import patch

        src = Source()
        catalog = dict(render_authorized=False, publication_authorized=False, characters=src.rows)
        with TemporaryDirectory() as tmp, patch("inventory_view.html", return_value="fixture"), \
             patch.object(sync.selection, "REGISTER", ()):
            root = Path(tmp).resolve()
            self.assertTrue(inventory_refresh.publish(catalog, root, src))
            prior = (root / "current").resolve()
            self.assertFalse(inventory_refresh.publish(catalog, root, src))
            src.ledger["hold#visual-bible#samson"] = {"held": True}
            with self.assertRaises(ValueError):
                inventory_refresh.publish(catalog, root, src)
            self.assertEqual(prior, (root / "current").resolve())
