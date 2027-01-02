"""A reviewed identity and its editorial context produce a stable first request."""

import unittest
from pathlib import Path

import guide_intake as producer


class IntakeTests(unittest.TestCase):
    def test_reference_cleanup_handles_both_word_orders_and_keeps_features(self):
        clean = producer.portrait_expression
        for original, expected in (
            ("Quietly attentive, lips just parted.", "Quietly attentive, lips gently closed."),
            ("His mouth is slightly open in mid-sentence.", "His lips rest together as he listens."),
            ("a faint gap between the front teeth in a natural smile", "a gentle closed-mouth smile"),
            ("an irrepressible grin", "a subtle grin"),
            ("Let his parted lips suggest a measured answer.",
             "Give him a focused look with relaxed, closed lips."),
            ("lips slightly parted in the quiet certainty of speech",
             "lips gently closed in quiet confidence"),
            ("dry, slightly parted lips", "dry, closed lips"),
            ("broad smile lines and a parted beard", "broad smile lines and a parted beard"),
            (producer.FRONT_VIEW, producer.FRONT_VIEW),
        ):
            with self.subTest(original=original):
                self.assertEqual(clean(original), expected)
                self.assertEqual(clean(expected), expected)

    def test_weights_vary_by_individual_and_freeze_on_replay(self):
        pairs = [
            {"role": "mother", "trait": "a narrow nose"},
            {"role": "father", "trait": "a dimple"},
        ]
        outcomes = set()
        for i in range(48):
            actual = producer.family_direction(f"example/child-{i}", 1, pairs)
            self.assertEqual(
                actual, producer.family_direction(f"example/child-{i}", 1, pairs[::-1])
            )
            text, weights = actual
            self.assertEqual(sum(weights.values()), 100)
            self.assertIn("a narrow nose", text)
            outcomes.add(weights["mother"])
        self.assertTrue({35, 50, 65} <= outcomes)

    def test_child_never_becomes_a_parent(self):
        text, weights = producer.family_direction(
            "joshua/parent", 1, [{"role": "child", "trait": "a shallow chin cleft"}]
        )
        self.assertEqual(weights, {})
        self.assertIn("shallow chin cleft", text)
        self.assertNotIn("%", text)

    def test_no_unreviewed_draft_or_empty_roster(self):
        with self.assertRaisesRegex(ValueError, "editorial"):
            producer.read_roster(b"[]")
        for roster in ([], [{"identity": "same"}] * 2, [{"identity": str(i)} for i in range(9)]):
            with self.assertRaises(ValueError):
                producer.select(roster, [])

    def test_wrong_or_unavailable_identity_fails_closed(self):
        with self.assertRaises(ValueError):
            producer.select(
                [{"identity": "genesis/kenaz"}], [{"identity": "joshua/kenaz-father-of-othniel"}]
            )

    def test_entire_draft(self):
        root = Path(__file__).resolve().parents[2]
        if not (root / "production/portraits/ledger.json").exists():
            self.skipTest("Full rehearsal requires the frozen export inputs")
        import guide_history as h

        history = h.encode(h.compile_history(h.Source(root)))
        requests, report = producer.prepare(history, root)
        self.assertEqual((requests, report), producer.prepare(history, root))
        self.assertEqual(report["next_chapter"], "Judges 1")
        (row,) = requests
        self.assertEqual(row["subject"], "kenaz-father-of-othniel-older-adult")
        self.assertEqual(row["references"], [])
        self.assertEqual(row["metadata"]["family_cues"][0]["role"], "child")
        self.assertEqual(row["metadata"]["reference"], "Joshua 15:17")
        for phrase in ("shallow cleft", "russet", "grey curls", "watercolor", "engraved pen"):
            self.assertIn(phrase, row["prompt"])
        for phrase in ("Arba", "Caleb", "Genesis", "%"):
            self.assertNotIn(phrase, row["prompt"])
        with self.assertRaises(ValueError):
            producer.prepare(history + b" ", root)
