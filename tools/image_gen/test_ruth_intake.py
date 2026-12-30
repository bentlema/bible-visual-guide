"""Check the editorial boundary and family decisions without AWS or image access."""

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import ruth_intake as ruth


class RuthInventory(unittest.TestCase):
    def test_rejects_changed_inputs(self):
        with self.assertRaisesRegex(ValueError, "history"):
            ruth.inventory(b"{}")
        with self.assertRaisesRegex(ValueError, "Scripture"):
            ruth.passages(b"Ru 1:1 Missing verses")
        with self.assertRaisesRegex(ValueError, "editorial"):
            ruth.judges.read(b"{}", ruth.INTAKE_SHA)

    def test_exact_wording_and_contiguous_coverage(self):
        text = {"1:1": "A certain man", "1:2": "Naomi"}
        ruth.anchor({"wording": "Naomi", "anchors": ["1:2"]}, text)
        for bad in ("Nao", "Mara", ""):
            with self.assertRaisesRegex(ValueError, "Ruth"):
                ruth.anchor({"wording": bad, "anchors": ["1:2"]}, text)
        with self.assertRaisesRegex(ValueError, "coverage"):
            ruth.joshua.coverage(text, {"1": {"review": "Family", "verses": 1}}, 0, 1)

    def test_only_identified_relatives_with_evidence(self):
        people = {"ruth/boaz", "ruth/obed", "ruth/ruth"}
        family = {
            "child": "ruth/obed",
            "father": "ruth/boaz",
            "mother": "ruth/ruth",
            "anchors": ["4:13"],
        }
        text = {"4:13": "So Boaz took Ruth"}
        ruth.check_parentage([family], people, text)
        for change in (
            {"father": "ruth/missing"},
            {"father": "ruth/obed"},
            {"mother": "ruth/boaz"},
            {"anchors": ["4:23"]},
            {"anchors": []},
        ):
            with self.assertRaises(ValueError):
                ruth.check_parentage([dict(family, **change)], people, text)
        with self.assertRaises(ValueError):
            ruth.check_parentage([family, family], people, text)
        with self.assertRaises(ValueError):
            ruth.check_parentage(
                [
                    family,
                    {"child": "ruth/boaz", "father": "ruth/obed", "anchors": ["4:13"]},
                ],
                people,
                text,
            )

    def test_prior_identity_and_hold_cannot_become_new(self):
        row = {
            "wording": "Ruth",
            "name": "Ruth",
            "anchors": ["1:4"],
            "note": "Witness",
            "stage_id": "adult",
        }
        data = {
            "candidates": {"ruth": row},
            "holds": {},
            "reused": {},
            "aliases": {},
            "parentage": [],
        }
        text = {"1:4": "Ruth"}
        ruth.check_people(data, text, set(), {})
        with self.assertRaises(ValueError):
            ruth.check_people(data, text, {"ruth"}, {})
        data["reused"]["genesis/tamar"] = dict(row)
        with self.assertRaises(ValueError):
            ruth.check_people(data, text, set(), {"genesis/tamar": "identity_hold"})

    def test_book(self):
        if not (ruth.ROOT / "production/portraits/ledger.json").exists():
            self.skipTest("Full check needs the historical Guide registries")
        import guide_history as h

        report = ruth.inventory(h.encode(h.compile_history(h.Source(ruth.ROOT))))
        self.assertEqual(
            (report["verses_reviewed"], report["total_chapters_reviewed"]), (85, 236)
        )
        self.assertEqual(report["next_chapter"], "1 Samuel 1")
        self.assertEqual(
            [len(report[k]) for k in ("candidates", "reused", "holds")], [16, 10, 1]
        )
        self.assertFalse(report["render_authorized"])
        self.assertEqual(report["aliases"]["Mara"]["identity"], "ruth/naomi")
        self.assertIn("mother-of-orpah", report["holds"])
        self.assertIn("genesis/hezron-son-of-pharez", report["reused"])
        self.assertNotIn("genesis/hezron-son-of-reuben", report["reused"])
        self.assertEqual(report["reused"]["exodus/naashon"]["wording"], "Nahshon")
        parents = {row["child"]: row for row in report["parentage"]}
        self.assertEqual(parents["ruth/obed-son-of-boaz"]["mother"], "ruth/ruth")
        self.assertEqual(parents["ruth/obed-son-of-boaz"]["father"], "ruth/boaz")
        self.assertEqual(parents["ruth/david"]["father"], "ruth/jesse-father-of-david")
        self.assertEqual(report["candidates"]["obed-son-of-boaz"]["stage_id"], "infant")
        self.assertEqual(report["candidates"]["david"]["stage_id"], "genealogy-only")


if __name__ == "__main__":
    unittest.main()
