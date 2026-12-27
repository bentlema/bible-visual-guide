"""Intake is read-only, spans the Old Testament and remains separate from releases."""
import copy
import json
from pathlib import Path
import sys
import tempfile
import unittest

from scripts.identity_claims import load_sources
from scripts.portrait_targets import (ROOT, REGISTRY, targets, chapter_counts,
                                      candidates, inventory, reviewed)

sys.path.insert(0, str(ROOT / "scripts"))
import portrait_continuity as continuity
from series_policy import Packet


class OldTestament(unittest.TestCase):
    def test_boundary_and_all_series_tokens(self):
        rows = targets()
        counts = chapter_counts()
        self.assertEqual(len(rows), 39)
        self.assertEqual(sum(map(len, counts.values())), 929)
        self.assertEqual(counts["Mal"][4], 6)
        self.assertNotIn("Mt", counts)
        for row in rows:
            token = row["token"]
            scope = f"20261226-{token}-fixture"
            self.assertEqual(continuity.book(scope), token)
            group = dict(scope=scope, release_sha256="a"*64,
                         members=[[f"person-{n}", "adult", 1] for n in range(8)])
            packet = Packet(scope, dict(schema=1, purpose="read-verified-originals",
                                        decision="approved", packets=[group]))
            self.assertEqual(packet.registry, str(REGISTRY / (token + "-v1.json")))
        for token in ("matthew", "1-samuel", "song-of-solomon", "unknown"):
            with self.assertRaises(ValueError):
                continuity.book(f"20261226-{token}-fixture")

    def test_numbered_and_multiword_identity_anchors(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            (root / REGISTRY).mkdir(parents=True)
            (root / "source").mkdir()
            (root / "source/data").symlink_to(ROOT / "source/data")
            (root / REGISTRY / "portrait-targets.json").write_bytes(
                (ROOT / REGISTRY / "portrait-targets.json").read_bytes())
            cases = [("1samuel","1 Samuel","1Sa"), ("songofsolomon","Song of Solomon","Song"),
                     ("malachi","Malachi","Mal")]
            for token, name, code in cases:
                doc = dict(book=name, people={token:dict(anchors=[name + " 1:1"])})
                (root / REGISTRY / (token + "-v1.json")).write_text(json.dumps(doc))
            passages, people = load_sources(root)
            for token, _, code in cases:
                self.assertEqual(people[token], passages[code + " 1:1"][0])

    def test_chapter_progress_and_holds(self):
        book = targets()[5]
        data = json.loads((ROOT / REGISTRY / "joshua-v1.json").read_text())
        counts = chapter_counts()["Jos"]
        self.assertEqual(reviewed(book, None, counts), 0)
        self.assertGreaterEqual(reviewed(book, data, counts), 8)
        for problem in ("gap", "wrong count", "false completion"):
            altered = copy.deepcopy(data)
            if problem == "gap":
                del altered["chapters"]["2"]
            elif problem == "wrong count":
                altered["chapters"]["1"]["verses"] += 1
            else:
                altered["coverage"] = dict(status="complete", through_chapter=1)
            with self.assertRaises(ValueError):
                reviewed(book, altered, counts)
        data["people"]["king-of-ai"]["identity_hold"] = "fixture"
        screened = candidates(data, {"rahab-of-jericho"})
        for person in ("rahab-of-jericho", "king-of-ai", "joshua", "moses"):
            self.assertNotIn(person, screened)

    def test_joshua_text_only_preparation(self):
        first = inventory(set())[5]["candidates"][:8]
        self.assertEqual(first, ["rahab-of-jericho", "king-of-jericho", "father-of-rahab",
                                 "mother-of-rahab", "achan-son-of-carmi", "carmi-father-of-achan",
                                 "zabdi-father-of-carmi", "king-of-ai"])
        rows = [dict(person_id=k, prompt="Fixture " + k,
                     reference=continuity.profile("joshua/" + k)["anchors"][0]) for k in first]
        draft = dict(scope="20261226-joshua-fixture", groups=[rows])
        self.assertEqual(continuity.parent_roster(draft)[1], [])
        reviewed_doc = continuity.prepare(draft)
        self.assertEqual(len(reviewed_doc["continuity"]), 8)
        self.assertEqual(reviewed_doc["groups"][0][0]["prompt"].count("Subtle family cue:"), 2)
