"""Synthetic cases for the private roster audit."""
import unittest
from portrait_audit import summarize


class PortraitAuditTests(unittest.TestCase):
    def run_counts(self, scenes):
        rows = [{"id": k, "frontal": {"prompt_sha256": k}} for k in ("a", "b")]
        rows.append({"id": "c", "frontal": None})
        studies = [{"id": "p", "reconciles": ["q"]}, {"id": "c", "reconciles": ["q"]}]
        books = {"Book": [[1, i, i, "draft", cast, hold]
                          for i, (cast, hold) in enumerate(scenes, 1)]}
        return summarize(rows, [{"id": "q"}], studies, {"a"}, books)

    def test_stage_overrides_selected_and_unassigned_is_separate(self):
        stats = self.run_counts([(["a"], []), (["a"], ["a"]), ([], [])])
        for key in ("matched", "held", "unassigned"):
            self.assertEqual(stats["sections"][key], 1)
        self.assertEqual(stats["unique_single_prompt_candidates"], 0)

    def test_only_one_missing_primary_with_prompt_and_no_study(self):
        stats = self.run_counts([(["a", "b"], []), (["b", "b"], []),
                                 (["c"], []), (["b", "c"], []), (["p"], ["p"])])
        self.assertEqual(stats["top_five_section_counts"], [2])
        self.assertEqual(stats["sections"]["includes_missing_prompt"], 2)
        self.assertEqual(stats["questions_with_study_reference"], 1)
        self.assertEqual(stats["missing_with_study"], 1)
        self.assertEqual(stats["proposed_ids_in_cast_outside_roster"], 1)

    def test_unheld_proposal_fails(self):
        with self.assertRaises(ValueError):
            self.run_counts([(["p"], [])])

    def test_study_outside_cast_fails(self):
        with self.assertRaises(ValueError):
            self.run_counts([(["a"], ["p"])])
