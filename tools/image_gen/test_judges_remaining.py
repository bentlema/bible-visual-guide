"""Exercise the draft boundary without credentials, rendering, or live approvals."""

import sys
import unittest
from copy import deepcopy
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import judges_remaining as r


def brief(pid="samson"):
    return {
        "identity": "judges/" + pid,
        "reference": "Judges 14:5",
        "stage_id": "adult",
        "subject_direction": "Paint him alone.",
        "setting_direction": "Light across the vineyard.",
        "composition": "Eye level.",
        "parents": {"mother": "judges/mom", "father": "judges/dad"},
        "traits": {"mother": "mouth", "father": "hairline"},
    }


def report():
    return {
        "history_sha256": r.j.joshua.REVIEWED,
        "intake_sha256": r.j.INDEX_SHA,
        "candidates": {
            "samson": {
                "name": "Samson",
                "anchors": ["14:5"],
                "stage_id": "adult",
                "note": "Two parents",
            },
            "mom": {"stage_id": "adult"},
            "dad": {"stage_id": "older-adult"},
        },
        "holds": {},
    }


class RemainingJudges(unittest.TestCase):
    def test_order_weights_and_new_identity(self):
        item = r.portrait(brief(), report(), {"mom", "dad"}, "a" * 64)
        m = item["metadata"]
        self.assertEqual(
            m["parents"],
            [
                {
                    "role": "father",
                    "person_id": "dad",
                    "job": "visual-bible/dad-older-adult/v001",
                },
                {
                    "role": "mother",
                    "person_id": "mom",
                    "job": "visual-bible/mom-adult/v001",
                },
            ],
        )
        self.assertEqual(m["artistic_weights"], {"father": 55, "mother": 45})
        self.assertEqual(m["review_policy"], "guide-likeness-v1")
        self.assertFalse(m["owner_likeness_required"])
        self.assertEqual(item["references"], [])
        self.assertIn("first image shows the father", item["prompt"])
        self.assertIn("second shows the mother", item["prompt"])

    def test_single_parent_and_no_parent(self):
        b = brief()
        del b["parents"]["father"], b["traits"]["father"]
        item = r.portrait(b, report(), {"mom"}, "a" * 64)
        self.assertIn("only reference shows the mother", item["prompt"])
        self.assertEqual(item["metadata"]["artistic_weights"], {})
        b.update(parents={}, traits={})
        item = r.portrait(b, report(), set(), "a" * 64)
        self.assertEqual(item["metadata"]["parents"], [])
        self.assertNotIn("reference", item["prompt"])

    def test_invalid_parent_age_passage_and_hold(self):
        for changed in (
            {"parents": {"father": "judges/mom", "mother": "judges/mom"}},
            {"parents": {"father": "judges/samson", "mother": "judges/mom"}},
            {"traits": {"mother": "eyes"}},
            {"stage_id": "youth"},
            {"reference": "Judges 1:1"},
            {"identity": "ruth/samson"},
            {"composition": ""},
        ):
            with self.subTest(changed=changed), self.assertRaises(ValueError):
                r.portrait(dict(brief(), **changed), report(), {"mom", "dad"}, "a" * 64)
        with self.assertRaises(ValueError):
            r.portrait(brief(), report(), {"mom"}, "a" * 64)
        for held in ["samson", "dad"]:
            with self.assertRaises(ValueError):
                r.portrait(
                    brief(), dict(report(), holds={held: {}}), {"mom", "dad"}, "a" * 64
                )

    def test_frozen_inputs(self):
        with self.assertRaises(ValueError):
            r.prepare(b"{}")
        with self.assertRaises(ValueError):
            r.j.read(b"[]", r.PINS[4])

    def test_all_nine_rosters(self):
        if not (r.j.ROOT / r.j.DIR / r.j.INDEX).is_file():
            self.skipTest("The sparse checkout omits the editorial files")
        editorial = r.j.editorial(r.j.ROOT)
        rep = report()
        for kind in ("candidates", "holds"):
            rep[kind] = {
                k: v for s in editorial["inventory"] for k, v in s[kind].items()
            }
        prior = r.j.compile_rosters(editorial["rosters"], rep)
        sheets = r.sheets(r.j.ROOT)
        groups = r.compile_waves(sheets, prior, rep)
        self.assertEqual(
            [[len(s) for s in w] for w in groups], [[8, 8, 8], [8, 8], [7]]
        )
        items = [item for wave in groups for sheet in wave for item in sheet]
        self.assertEqual(
            [sum(len(i["metadata"]["parents"]) == n for i in items) for n in range(3)],
            [30, 13, 4],
        )
        self.assertEqual(
            sum(i["metadata"]["stage_id"] in ("child", "youth") for i in items), 2
        )
        bad = deepcopy(sheets)
        bad[4][0] = sheets[4][1]
        with self.assertRaises(ValueError):
            r.compile_waves(bad, prior, rep)
        bad = deepcopy(sheets)
        bad[4][0]["parents"]["father"] = sheets[5][0]["identity"]
        with self.assertRaises(ValueError):
            r.compile_waves(bad, prior, rep)
        self.assertEqual(
            r.j.digest(groups),
            "1695678eb2691d8918311266ca74decda2cd480130455f0010ac6f7315b1a01a",
        )
