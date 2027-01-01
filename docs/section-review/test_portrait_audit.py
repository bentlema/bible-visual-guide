"""Synthetic cases for the private roster audit."""
import unittest
from unittest.mock import Mock
from portrait_audit import check_findings, check_routes, summarize


class PortraitAuditTests(unittest.TestCase):
    def test_findings(self):
        pce = Mock()
        pce.read_bytes.return_value = b"Ge 1:1 text\n"
        row = dict(id="question/a", anchor="Genesis 1:1", finding="Keep distinct.")
        self.assertEqual(check_findings([row, dict(row, id="question/b")], pce), 2)
        for changes in ({}, {"finding": "  "}, {"anchor": "Genesis 1:2"}, {"finding": None}):
            other = dict(row, id="question/b") if changes else row
            with self.subTest(changes=changes), self.assertRaises(ValueError):
                check_findings([row, dict(other, **changes)], pce)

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

class RouteTests(unittest.TestCase):
    def setUp(self):
        self.questions = [{"id": "q", "anchors": ["John 1:40"]}]
        self.register = [{"id": "q", "anchor": "John 1:40", "route": "study"}]
        self.studies = [{"reconciles": ["q"]}]

    def test_shared_question_counts_once(self):
        self.assertEqual(check_routes(self.questions, self.studies * 2, self.register), {"study": 1})

    def test_register_drift(self):
        for invalid in ([], self.register * 2, [dict(self.register[0], anchor="John 1:41")],
                        [dict(self.register[0], route="identity")]):
            with self.assertRaises(ValueError):
                check_routes(self.questions, self.studies, invalid)

    def test_unknown_study_reference(self):
        with self.assertRaises(ValueError):
            check_routes(self.questions, [{"reconciles": ["other"]}], self.register)
