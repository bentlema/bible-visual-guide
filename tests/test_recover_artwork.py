"""Historical path lookup and single-item handoff without AWS access."""
import contextlib
import io
import json
from pathlib import Path
import subprocess
import sys
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import recover_artwork as lookup


class ArtworkRecoveryTests(unittest.TestCase):
    def setUp(self):
        self.paths = ["production/portraits/originals/isaac.png", "assets/alias.png"]
        self.key = "people/individuals/isaac/adult/v001/original.png"
        self.shards = [f"publication/migration/351d6447/people-{i:03d}.json" for i in range(16)]
        self.row = dict(key=self.key, paths=self.paths, bytes=99, sha256="d"*64,
                        version_id="specific", media_type="image/png")
        self.catalog = {name: dict(key=self.key, sha256="d"*64) for name in self.paths}
        self.docs = {shard: dict(schema=1, bucket=lookup.recovery.BUCKET, objects=[],
                                 source_commit="351d6447"+"a"*32, catalog_blob="b"*40)
                     for shard in self.shards}
        self.docs[self.shards[5]]["objects"].append(self.row)
        def git(*args):
            if args == ("rev-parse", lookup.COMMIT+":docs/asset-layout.json"):
                return lookup.CATALOG.encode()
            if args == ("cat-file", "blob", lookup.CATALOG):
                return json.dumps(dict(assets=self.catalog)).encode()
            self.assertEqual(args, ("ls-tree", "-r", "--name-only", lookup.COMMIT, "--",
                                    "publication/migration"))
            return "\n".join(self.shards).encode()
        def pinned(commit, shard):
            self.assertEqual(commit, "4b458714bdddceaa1847b5c3b45dcd0b5a696b40")
            return self.docs[shard]
        for mock in (patch.object(lookup, "git", git), patch.object(lookup.recovery, "pinned", pinned),
                     patch.object(lookup.os, "umask"), patch.object(lookup.recovery, "aws",
                                                                side_effect=AssertionError("AWS"))):
            mock.start()
            self.addCleanup(mock.stop)

    def test_original_alias_and_comparison(self):
        with patch.object(lookup.recovery, "recover", return_value="private.png") as recover, \
                contextlib.redirect_stdout(io.StringIO()):
            for name in self.paths:
                self.assertEqual(lookup.main(["--profile", "admin", name]), 0)
                recover.assert_called_once_with(lookup.COMMIT, self.shards[5], self.key)
                recover.reset_mock()
        name = "production/portraits/keys/batch/comparison.jpg"
        key = "people/comparison-keys/numbers/batch/comparison/v001/original.jpg"
        self.row.update(paths=[name], key=key, media_type="image/jpeg")
        self.catalog[name] = dict(key=key, sha256=self.row["sha256"])
        self.assertEqual(lookup.resolve(name), (self.shards[5], key))

    def test_exact_unique_path_and_integrity(self):
        name = self.paths[0]
        for bad in ("isaac.png", "./"+name, "/"+name, "../"+name, name.upper(), self.key):
            with self.assertRaises(ValueError):
                lookup.resolve(bad)
        for change in (dict(paths=[name, name]), dict(sha256="0"*64), dict(version_id="null"),
                       dict(paths=["other.png"]), dict(key=self.key.replace("isaac", "abraham"))):
            with patch.dict(self.row, change), self.assertRaises(ValueError):
                lookup.resolve(name)
        self.docs[self.shards[-1]]["objects"].append(self.row)
        with self.assertRaises(ValueError):
            lookup.resolve(name)
        self.shards.pop()
        with self.assertRaises(ValueError):
            lookup.resolve(name)

    def test_hide_private_error(self):
        error = subprocess.CalledProcessError(1, ["private command"], stderr=b"private body")
        stream = io.StringIO()
        with patch.object(lookup.recovery, "recover", side_effect=error), contextlib.redirect_stderr(stream):
            self.assertEqual(lookup.main(["--profile", "admin", self.paths[0]]), 1)
        self.assertNotIn("private", stream.getvalue())


if __name__ == "__main__":
    unittest.main()
