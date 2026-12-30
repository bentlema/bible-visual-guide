"""The inventory is evidence, never an implied release."""

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import judges_intake as j


class JudgesInventory(unittest.TestCase):
    def test_wording(self):
        text = {"1:2": "Judah shall go up."}
        j.anchor({"wording": "Judah", "anchors": ["1:2"]}, text)
        for bad in ("Juda", "Judah went", ""):
            with self.assertRaises(ValueError):
                j.anchor({"wording": bad, "anchors": ["1:2"]}, text)

    def test_candidate_and_selection(self):
        brief = dict(
            identity="judges/new",
            stage_id="adult",
            reference="Judges 1:2",
            subject_direction="One adult",
            setting_direction="Hill",
            composition="Side",
        )
        profile = dict(
            name="New", anchors=["1:2"], stage_id="adult", note="Independent"
        )
        report = dict(
            candidates={"new": profile},
            intake_sha256="1" * 64,
            history_sha256=j.joshua.REVIEWED,
        )
        items = j.compile_rosters([[brief]], report)
        self.assertEqual("new-adult", items[0][0]["subject"])
        self.assertEqual([], items[0][0]["references"])
        for invalid in (
            [[], [brief]],
            [[brief], [brief]],
            [[dict(brief, reference="Judges 1:3")]],
            [[dict(brief, identity="judges/other")]],
            [[dict(brief, stage_id="child")]],
        ):
            with self.assertRaises(ValueError):
                j.compile_rosters(invalid, report)

    def test_provenance(self):
        with self.assertRaises(ValueError):
            j.inventory(b"{}")
        with self.assertRaises(ValueError):
            j.passages(b"Jg 1:2 altered")
        with self.assertRaises(ValueError):
            j.read(b"{}", "0" * 64)

    def test_full_history_and_exact_feed(self):
        if not (j.ROOT / "production/portraits/ledger.json").exists():
            self.skipTest("This checkout omits the historical registry")
        import guide_history as h

        report = j.inventory(h.encode(h.compile_history(h.Source(j.ROOT))))
        self.assertEqual(
            (report["total_chapters_reviewed"], report["next_chapter"]), (232, "Ruth 1")
        )
        self.assertEqual(
            [len(report[k]) for k in ("candidates", "reused", "holds")], [71, 42, 11]
        )
        self.assertIn("joshua/kenaz-father-of-othniel", report["reused"])
        groups = j.compile_rosters(j.editorial(j.ROOT)["rosters"], report)
        self.assertEqual([len(g) for g in groups], [8, 8, 8])
        self.assertFalse(report["render_authorized"])
        self.assertNotIn(
            "samson", {x["metadata"]["person_id"] for g in groups for x in g}
        )
        self.assertEqual(
            j.digest(groups),
            "15bb0061d2dc5a01157adedda61eab040621d0cfb66b3ba4d4702f7e9595ed30",
        )
