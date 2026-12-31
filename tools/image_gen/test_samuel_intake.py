"""Verify source boundaries, disambiguation and family evidence offline."""

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import samuel_intake as samuel


class FirstSamuel(unittest.TestCase):
    def test_changed_input_or_partial_name_cannot_match(self):
        with self.assertRaisesRegex(ValueError, "Scripture"):
            samuel.passages(b"1Sa 1:1 A replacement")
        with self.assertRaisesRegex(ValueError, "history"):
            samuel.inventory(b"{}")
        text = {"1:1": "Elkanah, the son of Jeroham"}
        samuel.anchor({"wording": "Elkanah", "anchors": ["1:1"]}, text)
        for wording in ("Elkan", "Jeroham son", "Hannah"):
            with self.assertRaisesRegex(ValueError, "wording"):
                samuel.anchor({"wording": wording, "anchors": ["1:1"]}, text)

    def test_parent_needs_evidence_and_cannot_form_a_cycle(self):
        m = {
            "child": "a",
            "mother": "b",
            "anchors": ["1:2"],
            "traits": {"mother": "brow"},
        }
        people = {"a", "b"}
        samuel.check_family([m], people, {"1:2"}, [])
        for rows in (
            [dict(m, anchors=[])],
            [dict(m, traits={})],
            [dict(m, mother="unknown")],
            [m, m],
            [m, dict(m, child="b", mother="a")],
        ):
            with self.assertRaises(ValueError):
                samuel.check_family(rows, people, {"1:2"}, [])
        with self.assertRaises(ValueError):
            samuel.check_family([m], people, {"1:2"}, [{"child": "a", "mother": "c"}])

    @unittest.skipUnless(
        (samuel.ROOT / "production/portraits/ledger.json").is_file(),
        "Requires Guide history",
    )
    def test_david_and_namesakes(self):
        import guide_history as history

        raw = history.encode(history.compile_history(history.Source(samuel.ROOT)))
        report = samuel.inventory(raw)
        self.assertEqual(
            (
                report["verses_reviewed"],
                report["total_chapters_reviewed"],
                report["next_chapter"],
            ),
            (810, 267, "2 Samuel 1"),
        )
        self.assertEqual(len(report["candidates"]), 80)
        self.assertEqual(len(report["holds"]), 18)
        self.assertEqual(len(report["reused"]), 22)
        self.assertEqual(len(report["parentage"]), 33)
        self.assertIn("ruth/david", report["reused"])
        self.assertNotIn("david", report["candidates"])
        self.assertIn("abinadab-son-of-saul", report["holds"])
        self.assertIn("abinadab-son-of-jesse", report["candidates"])
        self.assertEqual(
            report["aliases"]["Jerubbaal"]["identity"], "judges/gideon-son-of-joash"
        )
        self.assertFalse(report["render_authorized"])
