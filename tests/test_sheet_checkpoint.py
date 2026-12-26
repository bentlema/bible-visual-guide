import importlib.util
import json
from pathlib import Path
import tempfile
import unittest

spec = importlib.util.spec_from_file_location("sheet_checkpoint",
    Path(__file__).resolve().parents[1] / "scripts" / "sheet_checkpoint.py")
cp = importlib.util.module_from_spec(spec)
spec.loader.exec_module(cp)


class ResumeTests(unittest.TestCase):
    def setUp(self):
        scope = "20261226-numbers-fixture"
        self.stems = [str(i) + "-key" for i in range(8)] + ["comparison", "preview"]
        items = [dict(key=f"people/comparison-keys/numbers/{scope}/{s}/v001/original." +
                      ("jpg" if s == "comparison" else "png"), size=1, sha256=cp.digest(b"x"))
                 for s in self.stems]
        self.plan = json.dumps(dict(packet_id=scope, assets=items,
            members=[dict(person_id=str(i)) for i in range(8)])).encode()
        self.req = [dict(request_id=str(i), asset=dict(asset_id=s, packet_id=scope),
            source_sha256=cp.digest(self.plan), size=1, sha256=cp.digest(b"x"))
            for i, s in enumerate(self.stems)]
        self.ev = [dict(request_id=str(i), version_id=str(i), bytes=1, sha256=cp.digest(b"x"),
            status="verified", key=x["key"]) for i, x in enumerate(items)]

    def verify(self, e):
        return dict(request=self.req[int(e["request_id"])]), e

    def test_all_boundaries(self):
        for i, name in enumerate(self.stems + [None]):
            self.assertEqual(cp.next_slot(self.plan, self.req[:i], self.ev[:i], self.verify), name)

    def test_incomplete_duplicate_and_out_of_order(self):
        for req, ev in [(self.req[:1], []), ([], self.ev[:1]),
                        (self.req[1:], self.ev[1:]), (self.req[:1]*2, self.ev[:1]*2),
                        (self.req[:1], [dict(self.ev[0], sha256="changed")])]:
            with self.assertRaises(ValueError):
                cp.next_slot(self.plan, req, ev, self.verify)

    def test_restore_exact_outputs_only(self):
        with tempfile.TemporaryDirectory() as root:
            folder = Path(root)
            for name in cp.expected(self.plan):
                (folder / name).write_bytes(b"x")
            (folder / "ticket.json").write_text("excluded")
            archive = folder / "checkpoint.zip"
            digest = cp.save(self.plan, folder, archive)
            cp.restore(self.plan, archive, folder / "resume", digest)
            self.assertEqual(sorted(cp.expected(self.plan)),
                             sorted(p.name for p in (folder / "resume").iterdir()))
            with self.assertRaises(FileExistsError):
                cp.restore(self.plan, archive, folder / "resume", digest)
            with self.assertRaises(ValueError):
                cp.restore(self.plan + b" ", archive, folder / "bad", digest)
            archive.write_bytes(archive.read_bytes() + b"x")
            with self.assertRaises(ValueError):
                cp.restore(self.plan, archive, folder / "bad", digest)
            self.assertFalse((folder / "bad").exists())
