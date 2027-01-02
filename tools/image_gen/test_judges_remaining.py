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
    def test_new_portrait_replaces_old_pose_independently_of_parent_count(self):
        for roles in ((), ("mother",), ("father",), ("mother", "father")):
            b = brief()
            for key in ("parents", "traits"):
                b[key] = {k: b[key][k] for k in roles}
            b["composition"] = "Turn left in profile and look down."
            saved = deepcopy(b)
            args = b, report(), {"mom", "dad"}, "a" * 64
            item = r.portrait(*args)
            self.assertEqual(item["metadata"]["portrait_view"], "front-direct-v1")
            self.assertIn("face straight toward the viewer", item["prompt"])
            self.assertIn("Both eyes look directly at the viewer", item["prompt"])
            for cue in ("slight smirk", "subtle grin", "gentle smile", "focused, intense look",
                        "mouth closed", "no visible teeth", "broad smiles", "anger"):
                self.assertIn(cue, item["prompt"])
            self.assertNotIn(b["composition"], item["prompt"])
            self.assertEqual(b, saved)
            replay = r.portrait(*args, replay_frozen=True)
            self.assertNotIn(r.j.guide.FRONT_VIEW, replay["prompt"])
            self.assertIn(b["composition"], replay["prompt"])
            self.assertNotIn("portrait_view", replay["metadata"])
            self.assertEqual(
                item["metadata"]["artistic_weights"],
                replay["metadata"]["artistic_weights"],
            )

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

    def test_expression_preserves_smile_lines(self):
        normalize = r.j.guide.portrait_expression
        for old, new in (("slightly parted lips", "closed lips"),
                         ("a slightly open mouth", "a closed mouth"),
                         ("a broad smile", "a gentle smile"),
                         ("wide smile lines", "wide smile lines"),
                         ("small laugh lines", "small laugh lines"),
                         ("lips are parted to catch breath", "lips are gently closed"),
                         ("lips are parted in a quiet appeal", "lips are gently closed"),
                         ("lips slightly parted in the quiet certainty of speech",
                          "lips gently closed in quiet confidence"),
                         ("calling out from mount Gerizim", "on mount Gerizim"),
                         ("a broad smile line", "a broad smile line")):
            self.assertEqual(normalize(old), new)
            self.assertEqual(normalize(new), new)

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

    def load_rosters(self):
        if not (r.j.ROOT / r.j.DIR / r.j.INDEX).is_file():
            self.skipTest("The sparse checkout omits the editorial files")
        editorial = r.j.editorial(r.j.ROOT)
        rep = report()
        for kind in ("candidates", "holds"):
            rep[kind] = {
                k: v for s in editorial["inventory"] for k, v in s[kind].items()
            }
        prior = r.j.compile_rosters(editorial["rosters"], rep)
        return r.sheets(r.j.ROOT), prior, rep

    def test_reviewed_working_copies_are_offline_only(self):
        self.load_rosters()
        import judges_working as w
        from hashlib import sha256
        from unittest.mock import patch
        rows = w.working(r.j.ROOT)
        self.assertEqual(r.j.digest(rows), "cbd7a9bc4d63217cb77f85099b3a847b4150e6e96fed42dce162c61511140960")
        self.assertEqual(len({v["prompt_sha256"] for v in rows}), 41)
        self.assertEqual(sum(bool(v["held_parents"]) for v in rows), 5)
        self.assertEqual(sum(v["disposition"] == "correction-study" for v in rows), 29)
        paths = w.review_paths(rows)
        self.assertEqual({k: len(v) for k, v in paths.items()},
                         {"independent": 21, "verify-family": 3, "replace-parent": 5})
        self.assertEqual({v.split("/")[1] for v in paths["verify-family"]},
                         {"micah-of-mount-ephraim", "sisera", "gaal-son-of-ebed"})
        self.assertEqual({v.split("/")[1] for v in paths["replace-parent"]},
                         {"gideon-son-of-joash", "mother-of-abimelech-at-shechem",
                          "puah-son-of-dodo", "timnite-wife-of-samson",
                          "son-of-micah-consecrated-as-priest"})
        self.assertEqual(set().union(*paths.values()),
                         {v["original"] for v in rows if v["disposition"] == "correction-study"})
        damaged = deepcopy(rows)
        next(v for v in damaged if v["held_parents"])["held_parents"] = []
        with self.assertRaises(ValueError):
            w.review_paths(damaged)
        for row in rows:
            self.assertNotIn("job", row)
            self.assertNotIn("references", row)
            self.assertEqual(row["prompt_sha256"], sha256(row["prompt"].encode()).hexdigest())
            self.assertTrue(row["prompt"].endswith(w.r.j.guide.FRONT_VIEW))
            self.assertNotRegex(row["prompt"], "mid-sentence|parted lips|lowered eyes|lips are parted")
        with patch.object(w, "APPROVED", set()):
            with self.assertRaises(ValueError):
                w.working(r.j.ROOT)
        with patch.object(w, "APPROVED", w.APPROVED | {"samson"}):
            with self.assertRaises(ValueError):
                w.working(r.j.ROOT)

    def test_all_nine_rosters(self):
        sheets, prior, rep = self.load_rosters()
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

    def test_only_six_deferred_drafts_with_unchanged_family_and_age(self):
        sheets, prior, rep = self.load_rosters()
        original = {
            item["metadata"]["person_id"]: item
            for wave in r.compile_waves(sheets, prior, rep)
            for sheet in wave
            for item in sheet
        }
        before = deepcopy(sheets)
        drafts = r.deferred_drafts(sheets, rep)
        self.assertEqual(sheets, before)
        self.assertEqual(
            r.j.digest(drafts),
            "5bdd5e7de2219b5cc4a5fb5c320f3659bbb0bea4c5e1c7778428e7d758109fbb",
        )
        self.assertEqual(
            [[i["metadata"]["person_id"] for i in group] for group in drafts],
            [
                [
                    "jephthah",
                    "jether-firstborn-of-gideon",
                    "abimelech-son-of-gideon",
                    "jotham-son-of-jerubbaal",
                    "tola-son-of-puah",
                ],
                ["daughter-of-jephthah"],
            ],
        )
        for group in drafts:
            for item in group:
                meta = item["metadata"]
                old = original[meta["person_id"]]
                self.assertEqual(item["subject"], old["subject"])
                self.assertEqual(item["references"], [])
                self.assertIn(meta["appearance"], item["prompt"])
                self.assertIn(r.REFERENCE_EDITS[meta["person_id"]][1], meta["appearance"])
                self.assertNotIn("Part his lips", item["prompt"])
                self.assertIn(meta["region"], item["prompt"])
                self.assertTrue(item["prompt"].endswith(r.j.guide.FRONT_VIEW))
                self.assertNotIn(
                    old["prompt"].split(r.j.guide.STYLE)[1].strip(), item["prompt"]
                )
                for key in (
                    "stage_id",
                    "reference",
                    "family_cues",
                    "parents",
                    "artistic_weights",
                ):
                    self.assertEqual(meta[key], old["metadata"][key])
                for key in ("roster_sha256", "profile_sha256"):
                    self.assertNotEqual(meta[key], old["metadata"][key])
        for blocked in ("jephthah", "gideon-son-of-joash", "puah-son-of-dodo"):
            with self.assertRaises(ValueError):
                r.deferred_drafts(sheets, dict(rep, holds={blocked: {}}))
