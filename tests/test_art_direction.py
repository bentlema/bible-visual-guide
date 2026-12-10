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
