"""No cloud credentials or images required. Exercise the archive when checked out."""

import copy
import json
import sys
import unittest
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import character_inventory as inv
import guide_intake as guide
import inventory_view
import legacy_pose


class InventoryTests(unittest.TestCase):
    def test_age_view_and_revision_are_independent(self):
        items = [
            inv.asset_id("genesis/noah", stage, slot, revision)
            for stage in ("adult", "older-adult")
            for slot in ("primary", "left-profile")
            for revision in (1, 2)
        ]
        self.assertEqual(len(set(items)), 8)
        self.assertTrue(items[1].endswith("/v002"))
        for n in [0, True, 1000, "1"]:
            with self.assertRaises(ValueError):
                inv.asset_id("genesis/noah", "adult", "primary", n)

    def test_clean_a_copy_not_a_distinctive_feature(self):
        old = "Turn his face to the right. A scar under his left eye. Sunlight from the right."
        new = legacy_pose.frontal_text(old)
        self.assertIn("Turn", old)
        self.assertNotIn("Turn", new)
        self.assertIn("left eye", new)
        self.assertIn("from the right", new)
        self.assertEqual(new, legacy_pose.frontal_text(new))

    def test_conflicting_eye_direction_fails_before_dispatch(self):
        with self.assertRaises(ValueError):
            guide.front_subject("Lowered eyes and a solemn expression.")
        self.assertEqual(
            guide.front_subject("Her lowered eyes are bright with unshed tears."),
            "Her eyes are bright with unshed tears.",
        )
        self.assertIn("left", guide.front_subject("A mole beside his left eye."))

    def test_data_in_html_is_inert(self):
        page = inventory_view.html({"characters": [{"name": "</script><script>bad()"}]})
        self.assertNotIn("<script>bad()", page)

    def test_no_duplicate_or_unmatched_observation(self):
        with self.assertRaises(ValueError):
            inv.attach_notes([], {"unknown/v001": {}})


@unittest.skipUnless(
    (guide.ROOT / "production/portraits/ledger.json").is_file(),
    "Full history is outside this sparse checkout",
)
class ArchiveTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.catalog = inv.compile_catalog(guide.ROOT)
        cls.people = {p["id"]: p for p in cls.catalog["characters"]}

    def test_coverage_and_independent_likeness_states(self):
        self.assertEqual(len(self.people), 757)
        self.assertEqual(
            Counter(p["state"] for p in self.people.values()),
            {
                "approved": 611,
                "held": 35,
                "deferred": 6,
                "escalated": 9,
                "draft": 96,
            },
        )
        self.assertEqual(len(self.catalog["open_occurrences"]), 32)
        self.assertIn("Mara", self.people["ruth/naomi"]["aliases"])
        self.assertEqual(self.people["ruth/david"]["frontal"]["stage"], "youth")
        self.assertIsNone(self.people["genesis/abimelech-isaac"]["frontal"])
        self.assertFalse(self.catalog["render_authorized"])
        self.assertFalse(self.catalog["publication_authorized"])
        records = [v for p in self.people.values() for v in p["portraits"]]
        self.assertEqual(len(records), 630)
        self.assertEqual(len({v["asset_id"] for v in records}), 630)
        self.assertEqual(
            Counter(v["evidence"] for v in records),
            {"receipt": 373, "charge": 167, "reported": 2, "draft": 22, "frozen": 66},
        )
        self.assertEqual(
            [v["decision"] for v in self.people["genesis/matred"]["portraits"]],
            ["held", "approved"],
        )
        self.assertEqual(
            self.people["genesis/noah"]["frontal"]["based_on"].split("/")[-1], "v002"
        )
        self.assertTrue(
            all(
                v["observation"] is None
                for v in records
                if v["version"] == "v001" and v["stage"] == "flood-era"
            )
        )

    def test_every_draft_and_parent_boundary(self):
        drafts = [p["frontal"] for p in self.people.values() if p["frontal"]]
        self.assertEqual(len(drafts), 722)
        later = [b for p in self.people.values() for b in p.get("later_frontal", [])]
        self.assertEqual(len(later), 5)
        drafts.extend(later)
        for d in drafts:
            self.assertEqual(d["prompt"].count(guide.FRONT_VIEW), 1)
            self.assertNotRegex(
                d["prompt"].lower(),
                r"three[- ]quarter|eyes lowered|lowered eyes|near profile|gaze left|look slightly past",
            )
        self.assertEqual(
            self.people["ruth/obed-son-of-boaz"]["frontal"]["parents"],
            {"father": "ruth/boaz", "mother": "ruth/ruth"},
        )
        self.assertIn(
            "infant", self.people["ruth/jesse-father-of-david"]["frontal"]["note"]
        )
        child = self.people["judges/daughter-of-jephthah"]
        self.assertFalse(child["portraits"])
        self.assertEqual(child["frontal"]["parents"], {"father": "judges/jephthah"})
        wife = self.people["judges/timnite-wife-of-samson"]
        self.assertIn("lowered eyes", wife["portraits"][0]["prompt"])
        self.assertIn("unshed tears", wife["frontal"]["prompt"])
        self.assertIn("55%", self.people["judges/samson"]["frontal"]["prompt"])
        self.assertNotIn("s3://", json.dumps(self.catalog))

    def test_new_age_studies_preserve_ancestry_and_wait_for_the_right_stage(self):
        david = self.people["ruth/david"]
        self.assertEqual(
            david["frontal"]["parents"],
            {
                "father": "ruth/jesse-father-of-david",
                "mother": "1-samuel/mother-of-david",
            },
        )
        self.assertEqual(sum(david["frontal"]["artistic_weights"].values()), 100)
        self.assertEqual(david["later_frontal"][0]["after_stage"], "youth")
        self.assertIn("beard", david["later_frontal"][0]["prompt"])
        self.assertEqual(
            self.people["1-samuel/joel-son-of-samuel"]["frontal"]["reference_stages"],
            {"father": "adult"},
        )
        self.assertEqual(
            self.people["1-samuel/agag-king-of-amalek"]["frontal"]["parents"],
            {"mother": "1-samuel/mother-of-agag"},
        )
        samuel = self.people["1-samuel/samuel"]
        self.assertEqual(
            [b["stage"] for b in [samuel["frontal"], *samuel["later_frontal"]]],
            ["child", "adult", "older-adult"],
        )
        self.assertIn(
            "family_question",
            self.people["1-samuel/abiathar-son-of-ahimelech"]["frontal"],
        )
        self.assertNotIn("1-samuel/abinadab-son-of-saul", self.people)
        self.assertEqual(self.catalog["next_chapter"], "2 Samuel 1")

    def test_appearance_and_reference_survive_pose_revision(self):
        self.assertEqual(
            self.people["numbers/cozbi-daughter-of-zur"]["frontal"]["reference"],
            "Numbers 25:15",
        )
        self.assertEqual(
            self.people["numbers/zimri-son-of-salu"]["frontal"]["reference"],
            "Numbers 25:14",
        )
        for p in self.people.values():
            for v in p["portraits"]:
                if "Facial structure:" in v["prompt"]:
                    self.assertIn("Facial structure:", v["description"])
        self.assertIn(
            "full grey beard", self.people["genesis/adam"]["frontal"]["prompt"]
        )
        self.assertNotIn(
            "lifted chin", self.people["judges/mother-of-micah"]["frontal"]["prompt"]
        )
        self.assertNotIn(
            "first image shows the father",
            self.people["judges/samson"]["frontal"]["prompt"],
        )
        self.assertIn(
            "reference shows the father",
            self.people["judges/daughter-of-jephthah"]["frontal"]["prompt"],
        )

    def test_pinned_record_cannot_be_replaced_by_observations(self):
        rows = copy.deepcopy(self.catalog["characters"])
        before = json.dumps(rows)
        with self.assertRaises(ValueError):
            inv.attach_notes(
                rows, {"visual-bible/samson-adult/v001": {"sha256": "0" * 64}}
            )
        self.assertEqual(json.dumps(rows), before)
