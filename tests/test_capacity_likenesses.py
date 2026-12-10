import json
from pathlib import Path
import sys
import tempfile
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from capacity_likenesses import CAST_REVIEW, ROSTER, verify_likenesses
from queue import QueueError, fingerprint
from test_queue import png


class CastReleaseTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.words = "Distinct brow, wide-set eyes and a gently rounded jaw."
        self.cast = {"character_id": "fixture-person", "life_stage": "adult"}
        self.profile = self.write("art-direction/characters/fixture-person/v1.json", {
            "character_id": "fixture-person", "life_stages": [{"id": "adult"}]})
        portrait = self.root / "art-direction/portrait.png"
        portrait.write_bytes(png(8))
        self.approval = dict(self.cast, approved_by="owner", decision="approved",
                             approval_date="2026-12-10", approval_evidence="Synthetic fixture.",
                             resolved_likeness=self.words, profile=self.profile,
                             portrait=fingerprint(self.root, portrait))
        self.cast["approval"] = self.write("art-direction/approval.json", self.approval)
        self.build_roster()

    def write(self, path, data):
        dest = self.root / path
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_text(json.dumps(data))
        return fingerprint(self.root, dest)

    def build_roster(self, missing_person=False, wrong_words=False):
        rows, inventory = [], {}
        for n in range(100):
            sid = f"scene-{n}"
            inventory[sid] = [self.cast]
            words = "A generic person." if n == 99 and wrong_words else self.words
            path = self.root / f"production/prompts/{sid}.txt"
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(words)
            prompt = fingerprint(self.root, path)
            cast = [dict(self.cast, profile=self.profile["path"])]
            spec = self.write(f"art-direction/scenes/{sid}/v1.json", dict(
                scene_id=sid, cast=[] if n == 99 and missing_person else cast,
                profile_fingerprints=[self.profile], intended_description=words, candidate_prompt=prompt))
            rows.append(dict(id=sid, prompt=prompt, scene_spec=spec))
        groups = []
        for number, subset in enumerate((rows[:48], rows[48:])):
            groups.append(dict(count=len(subset), manifest=self.write(
                f"production/manifests/part{number}.json", dict(scenes=subset))))
        roster = self.write(ROSTER, dict(target_distinct_scenes=100, tranches=groups))
        self.write(CAST_REVIEW, dict(roster=roster, reviewer="000006/fixture", decision="ready",
                                     review_evidence="Synthetic independent decision", scenes=inventory))

    def test_exact_bytes_and_complete_inventory(self):
        self.assertEqual(verify_likenesses(self.root)["path"], CAST_REVIEW)
        for missing, words in [(True, False), (False, True)]:
            self.build_roster(missing, words)
            with self.assertRaises(QueueError):
                verify_likenesses(self.root)

    def test_mutated_profile_or_portrait_is_rejected(self):
        for fp in [self.profile, self.approval["portrait"]]:
            path = self.root / fp["path"]
            original = path.read_bytes()
            path.write_bytes(original + b" ")
            with self.assertRaises(QueueError):
                verify_likenesses(self.root)
            path.write_bytes(original)

    def test_unapproved_stage_or_missing_owner_decision_is_rejected(self):
        for change in [dict(life_stage="older"), dict(approved_by="editor"), dict(decision="proposed")]:
            self.cast["approval"] = self.write("art-direction/approval.json", dict(self.approval, **change))
            self.build_roster()
            with self.assertRaises(QueueError):
                verify_likenesses(self.root)
        (self.root / CAST_REVIEW).unlink()
        with self.assertRaises(QueueError):
            verify_likenesses(self.root)
