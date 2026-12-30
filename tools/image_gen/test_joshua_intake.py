"""Regression checks for the editorial continuation of the frozen Joshua register."""

import unittest
from pathlib import Path

import joshua_intake as intake


class JoshuaIntakeTests(unittest.TestCase):
    def test_cannot_read_a_different_history(self):
        with self.assertRaisesRegex(ValueError, "history digest"):
            intake.inventory(b'{"records":[]}')

    def test_cannot_read_a_different_text(self):
        with self.assertRaisesRegex(ValueError, "Scripture"):
            intake.passages(b"Jos 16:1 Another text")

    def test_changed_editorial_decision_requires_reconciliation(self):
        with self.assertRaisesRegex(ValueError, "intake"):
            intake.reviewed_notes(b'{"holds":{}}')

    def test_coverage_requires_a_contiguous_verse_review(self):
        text = {"16:1": "J", "16:2": "K", "17:1": "L"}
        notes = {
            "16": {"verses": 2, "review": "Places"},
            "17": {"verses": 1, "review": "Returnees"},
        }
        intake.coverage(text, notes, 15, 17)
        with self.assertRaises(ValueError):
            intake.coverage(text, notes, 14, 17)
        with self.assertRaises(ValueError):
            intake.coverage(text, notes, 15, 18)
        with self.assertRaises(ValueError):
            intake.coverage({"16:1": "J", "16:3": "K", "17:1": "L"}, notes, 15, 17)

    def test_namesakes_and_unapproved_people_cannot_substitute_for_a_return(self):
        people = {
            "genesis/nahor-brother-of-abraham": {
                "approved_version": "version:nahor-brother-of-abraham/adult/v001"
            }
        }
        mention = {"wording": "Nachor", "anchors": ["24:2"], "note": "Son of Terah"}
        text = {"24:2": "the father of Nachor"}
        key = "genesis/nahor-brother-of-abraham"
        with self.assertRaises(ValueError):
            intake.reuse({key: mention}, people, {key: "identity_hold"}, text)
        with self.assertRaises(ValueError):
            intake.reuse(
                {"genesis/nahor-father-of-terah": mention}, people, {key: "approved"}, text
            )
        with self.assertRaises(ValueError):
            intake.reuse({key: mention}, people, {key: "approved"}, {"24:2": "Nahor"})
        ok = intake.reuse({key: mention}, people, {key: "approved"}, text)
        self.assertEqual(ok[key]["approved_version"], people[key]["approved_version"])

    def test_verified_continuation(self):
        root = Path(__file__).resolve().parents[2]
        if not (root / "production/portraits/ledger.json").exists():
            self.skipTest("Full intake rehearsal requires the Guide metadata")
        import guide_history as h

        report = intake.inventory(h.encode(h.compile_history(h.Source(root))), root)
        self.assertEqual(len(report["reused"]), 57)
        self.assertEqual(report["total_chapters_reviewed"], 211)
        self.assertEqual(report["verses_reviewed"], 244)
        self.assertEqual(report["next_chapter"], "Judges 1")
        self.assertEqual(report["candidates"], [])
        self.assertFalse(report["render_authorized"])
        self.assertIn("genesis/nahor-brother-of-abraham", report["reused"])
        self.assertNotIn("genesis/nahor-father-of-terah", report["reused"])
        self.assertIn("numbers/noah-daughter-of-zelophehad", report["reused"])
        self.assertNotIn("genesis/noah", report["reused"])
        self.assertIn("numbers/shechem-son-of-gilead", report["reused"])
        self.assertIn("genesis/shechem", report["reused"])
        self.assertIn("exodus/joshua", report["reused"])
        self.assertNotIn("numbers/jeezer", report["reused"])
        self.assertEqual(report["holds"]["abiezer"]["compare_with"], "numbers/jeezer")
        self.assertEqual(report["age_notes"]["exodus/joshua"]["age_at_death"], 110)
