"""Read-only art-direction query and provenance tests."""
import importlib.util
import json
from pathlib import Path
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location("art_direction", ROOT / "scripts/art_direction.py")
MOD = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(MOD)

class ArtDirectionTests(unittest.TestCase):
    def test_seed_records_validate(self):
        self.assertGreaterEqual(MOD.validate(ROOT)["indexed_scene_count"], 2)

    def test_noah_impact_includes_pilot(self):
        result = MOD.impact(ROOT, "character", "noah")
        self.assertTrue({"genesis-007-v001-v005", "genesis-008-v006-v012"} <= {x["scene_id"] for x in result["affected"]})
        self.assertIn("indexed scenes only", result["coverage"])

    def test_latest_scene_revision_not_duplicate(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            path = root / "art-direction/scenes/example"
            path.mkdir(parents=True)
            for n in (1, 2):
                (path / f"v{n}.json").write_text(json.dumps({"scene_id": "example", "version": n, "passage": "Example", "cast": [{"character_id": "noah"}]}))
            self.assertEqual([2], [s["version"] for s in MOD.impact(root, "character", "noah")["affected"]])

    def test_reject_changed_fingerprint(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "sample").write_bytes(b"actual")
            with self.assertRaises(ValueError):
                MOD.check_fingerprint(root, {"path":"sample", "bytes":6, "sha256":"0"*64})

    def test_preview_uses_scene_and_profile_versions_and_overrides(self):
        import shutil
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            shutil.copytree(ROOT / "art-direction", root / "art-direction")
            sid = "genesis-007-v001-v005"
            scenes = root / "art-direction/scenes" / sid
            scene = MOD.read_json(scenes / "v1.json")
            cast = scene["cast"][0]
            profile = MOD.read_json(root / cast["profile"])
            profile["version"] = 2
            profile["life_stages"].append({
                "id": "fixture-stage", "visual_stage": "adult fixture",
                "appearance": {"beard": "stage beard", "hair": "stage hair"}})
            cast.update(profile="art-direction/characters/noah/v2.json", life_stage="fixture-stage",
                        appearance_overrides={"hair": "scene hair"})
            (root / cast["profile"]).write_text(json.dumps(profile))
            scene["version"] = 2
            (scenes / "v2.json").write_text(json.dumps(scene))
            draft = MOD.preview(root, sid)
            for term in ("Proposed text-only draft", "adult fixture", "beard: stage beard",
                         "hair: scene hair", "unspecified", "Genesis 7:6",
                         "honey-brown", "transparent watercolor", scene["lighting"]):
                self.assertIn(term, draft)
            self.assertNotIn("stage hair", draft)
            original = MOD.preview(root, sid, 1)
            self.assertIn("older, weathered", original)
            self.assertNotIn("scene hair", original)
            self.assertNotEqual(original, (ROOT / scene["exact_approved_prompt"]["path"]).read_text())

    def test_inspected_outputs_match_saved_attempts_and_review(self):
        scenes = {s["id"]: s for s in MOD.read_json(ROOT / "production/queue.json")["scenes"]}
        for sid in ("genesis-006-v009-v012", "genesis-007-v001-v005", "genesis-008-v006-v012"):
            original = scenes[sid]["artifacts"][0]
            path = ROOT / "art-direction/outputs" / sid / (original["attempt_id"] + ".json")
            out = MOD.read_json(path)
            attempt = next(a for a in scenes[sid]["attempts"] if a["id"] == original["attempt_id"])
            self.assertEqual(out["artifact"], original)
            self.assertEqual(out["exact_prompt"], attempt["prompt"])
            self.assertEqual(out["review_decision"], scenes[sid]["review"])
            self.assertEqual(out["inspection"]["artifact_sha256"], original["sha256"])
            self.assertTrue(out["observed_cast"])
        self.assertIn(sid, {r["scene_id"] for r in MOD.impact(ROOT, "character", "noah")["observed_character_outputs"]})
