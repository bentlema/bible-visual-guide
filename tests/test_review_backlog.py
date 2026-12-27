import copy
import json
from pathlib import Path
import shutil
import sys
import tempfile
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.append(str(ROOT / "scripts"))
import review_backlog as queue
from series_policy import digest

SCOPES = ["20261222-numbers-asriel-tahan", "20261222-numbers-nemuel-mother-of-jochebed",
          "20261226-numbers-evi-ammihud"]


def window():
    packets = []
    for scope in SCOPES:
        base = ROOT / "production/portraits" / scope
        release = (base / "batch-release.json").read_bytes()
        stages = queue.read(base / "storage-plan.json")["creatives"]
        packets.append(dict(scope=scope, release_sha256=digest(release),
                            members=[[p, stages[p]["stage_id"], 1]
                                     for p in json.loads(release)["new_portraits"]]))
    return dict(schema=1, purpose="read-verified-originals", decision="approved", packets=packets)


class Backlog(unittest.TestCase):
    def test_independent_lanes(self):
        progress = dict(zip(SCOPES, [(8, 8, False), (2, 2, False), (0, 0, False)]))
        report = queue.lanes(window(), lambda p: progress[p.SCOPE])
        self.assertEqual(report["publication"], SCOPES[:1])
        self.assertEqual(report["originals"], SCOPES[1:])
        progress[SCOPES[1]] = (4, 2, False)
        self.assertEqual(queue.lanes(window(), lambda p: progress[p.SCOPE])["reconcile"], SCOPES[1:2])
        self.assertFalse(any(queue.lanes(window(), lambda p: (8, 8, True)).values()))

    def test_bounds_and_duplicates(self):
        m = window()
        for change in (lambda ps: ps.append(ps[0]), lambda ps: ps[0]["members"].pop(),
                       lambda ps: ps[2]["members"].__setitem__(0, ps[0]["members"][0]),
                       lambda ps: ps[2].update(scope=ps[0]["scope"])):
            bad = copy.deepcopy(m)
            change(bad["packets"])
            with self.assertRaises(ValueError):
                queue.lanes(bad, lambda p: (0, 0, False))

    def test_durable_across_rotation_partial_review_and_tampering(self):
        with tempfile.TemporaryDirectory() as tmp, patch.object(queue, "ROOT", Path(tmp)):
            for scope in SCOPES[:2]:
                folder = Path(tmp) / "keys" / scope
                folder.mkdir(parents=True)
                source = ROOT / "production/portraits/keys" / scope
                for name in ("asset-plan.json", "receipt.json"):
                    shutil.copyfile(source / name, folder / name)
            self.assertEqual([r["scope"] for r in queue.backlog()], SCOPES[:2])
            self.assertEqual(sum(len(r["pending"]) for r in queue.backlog()), 16)
            path = folder / "owner-decisions.json"
            decision = queue.read(source / path.name)
            decision["decisions"].pop()
            path.write_text(json.dumps(decision))
            self.assertEqual([len(r["pending"]) for r in queue.backlog()], [8, 1])
            shutil.copyfile(source / path.name, path)
            self.assertEqual(len(queue.backlog()), 1)
            decision["decisions"][0]["original"]["sha256"] = "0" * 64
            path.write_text(json.dumps(decision))
            with self.assertRaises(ValueError):
                queue.backlog()
            path.unlink()
            receipt = queue.read(folder / "receipt.json")
            receipt["assets"].pop()
            (folder / "receipt.json").write_text(json.dumps(receipt))
            with self.assertRaises(ValueError):
                queue.backlog()
