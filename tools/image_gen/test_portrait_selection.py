import copy
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import portrait_selection as select


def family():
    rows = []
    for entry in select.REGISTER:
        asset = entry["asset_id"].rsplit("/", 1)[0] + "/v001"
        person = asset.split("/portraits/")[0]
        status = "escalated" if person == "judges/samson" else "approved"
        rows.append(dict(id=person, state=status, frontal={"based_on": asset},
                         portraits=[dict(asset_id=asset, decision=status, sha256=None)]))
    return rows


class Selection(unittest.TestCase):
    def test_family_and_pins(self):
        rows = family()
        old = copy.deepcopy(rows)
        select.index(rows)
        for p, previous in zip(rows, old):
            self.assertEqual(select.resolve(p, "adult", "primary")["version"], "v002")
            pin = previous["frontal"]["based_on"]
            self.assertIs(select.resolve(p, "adult", "primary", pin), p["portraits"][0])
            self.assertEqual({k: p[k] for k in previous}, previous)
            self.assertIsNone(select.resolve(p, "child", "primary"))
            self.assertIsNone(select.resolve(p, "adult", "standing"))
            self.assertIsNone(select.resolve(p, "adult", "primary", pin[:-1] + "9"))
        once = copy.deepcopy(rows)
        select.index(rows)
        self.assertEqual(rows, once)

    def test_held_and_unapproved(self):
        rows = family()
        rows[0]["state"] = "held"
        select.index(rows)
        self.assertIsNone(select.resolve(rows[0], "adult", "primary"))
        rows[1]["approved_revisions"][0]["decision"] = "pending"
        self.assertIsNone(select.resolve(rows[1], "adult", "primary"))

    def test_conflicts_fail_before_mutation(self):
        for change in ("missing", "digest", "duplicate"):
            rows = family()
            if change == "missing":
                rows.pop()
            elif change == "digest":
                rows[-1]["portraits"][0]["sha256"] = "0" * 64
            else:
                rows[-1]["portraits"].append(select.REGISTER[-1].copy())
            with self.assertRaises(ValueError):
                select.index(rows)
            self.assertNotIn("approved_revisions", rows[0])
