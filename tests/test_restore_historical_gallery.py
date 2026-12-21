import hashlib
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
import restore_historical_gallery as gallery


class RestoreTests(unittest.TestCase):
    def test_only_pinned_version_and_aliases(self):
        data = b"fixture"
        e = dict(bytes=len(data),sha256=hashlib.sha256(data).hexdigest(),version_id="-version",
                 content_type="image/png",key="fixture")
        def aws(*args):
            self.assertIn("--version-id=-version",args)
            self.assertEqual(args[:2],("s3api","get-object"))
            Path(args[-1]).write_bytes(data)
            return dict(VersionId="-version",ContentLength=len(data),ContentType="image/png",
                        ServerSideEncryption="AES256")
        with tempfile.TemporaryDirectory() as tmp, patch.object(gallery.recovery,"aws",side_effect=aws):
            root=Path(tmp)
            gallery.restore(root,(e,["assets/a.png","production/b.png"]))
            self.assertEqual((root/"production/b.png").read_bytes(),data)
            with self.assertRaises(ValueError):
                gallery.restore(root,(dict(e,sha256="0"*64),["assets/c.png","assets/d.png"]))
            self.assertFalse((root/"assets/c.png").exists())
            self.assertFalse((root/"assets/d.png").exists())

    def test_changed_catalog_rejected_before_aws(self):
        with patch.object(gallery,"git",return_value=b"changed"), patch.object(gallery.recovery,"aws") as aws:
            with self.assertRaises(ValueError):
                gallery.plan("a"*40, None)
            aws.assert_not_called()

    def test_direct_script_worker_pool(self):
        # A clean interpreter must use stdlib queue, even with scripts/queue.py
        # beside the entry point. The real plan uses the pool without AWS.
        root = Path(__file__).resolve().parents[1]
        commit = "4b458714bdddceaa1847b5c3b45dcd0b5a696b40"
        if subprocess.run(["git", "cat-file", "-e", commit], cwd=root,
                          stderr=subprocess.DEVNULL).returncode:
            self.skipTest("Full historical checkout unavailable")
        result = subprocess.run([sys.executable, "-B", "scripts/restore_historical_gallery.py",
                                 "--commit", commit], cwd=root, text=True,
                                capture_output=True, timeout=120)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("Validated 1236 versions and 1247 paths", result.stdout)

    def test_immutable_scripture_encoding(self):
        name = "source/data/TEXT-PCE.txt"
        data = b"Lord\x92s"
        with self.assertRaises(ValueError):
            gallery.validate_text(name, data)
        with patch.object(gallery, "PCE_SHA256", hashlib.sha256(data).hexdigest()):
            gallery.validate_text(name, data)
            with self.assertRaises(UnicodeDecodeError):
                gallery.validate_text("other.txt", data)
        source = Path(__file__).resolve().parents[1] / name
        if source.exists():
            gallery.validate_text(name, source.read_bytes())
