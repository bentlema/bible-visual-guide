import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]/"scripts"))
import private_packet_gallery as gallery


class GalleryTest(unittest.TestCase):
    def setUp(self):
        scope = "20261221-numbers-first-last"
        self.path = f"production/portraits/keys/{scope}/receipt.json"
        self.doc = dict(scope=scope, assets=[{}]*10, members=[
            dict(person_id=f"name-{i}", name="<Name>", reference="Numbers") for i in range(8)])

    def test_invalid_ids(self):
        self.doc["members"][1]["person_id"] = "../other"
        with self.assertRaises(ValueError):
            gallery.plan(self.path, self.doc)

    def test_gallery_and_interruption(self):
        with tempfile.TemporaryDirectory() as tmp, patch.object(Path, "home", return_value=Path(tmp)), \
             patch.object(gallery.recovery,"pinned",return_value=self.doc), \
             patch.object(gallery.recovery,"select") as select, patch.object(gallery.recovery,"recover") as recover:
            def fetch(commit, path, key):
                self.assertEqual((commit,path),("a"*40,self.path))
                p = Path(tempfile.mkdtemp(dir=tmp))/"recovered.png"
                p.write_bytes(b"fixture")
                return p
            recover.side_effect = fetch
            page = gallery.build("a"*40,self.path)
            self.assertEqual(select.call_count,10)
            self.assertEqual(len(list(page.parent.iterdir())),11)
            self.assertIn("&lt;Name&gt;",page.read_text())
            recover.side_effect = ValueError("failed")
            with self.assertRaises(ValueError):
                gallery.build("a"*40,self.path)
            self.assertEqual(list(Path(tmp).iterdir()),[page.parent])
