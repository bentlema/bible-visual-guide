"""The migration must fail closed on mismatched versions, decisions or joins."""

import unittest

import guide_history as h


class HistoryTest(unittest.TestCase):
    def test_only_the_exact_version_may_receive_a_decision(self):
        old = {"path": "old", "sha256": "a" * 64, "bytes": 111}
        self.assertTrue(h.same_original(old, old.copy()))
        for field, other in (("path", "v2"), ("sha256", "b" * 64), ("bytes", 112)):
            self.assertFalse(h.same_original(old, dict(old, **{field: other})))
        s3 = {"key": "k", "bucket": "b", "version_id": "abc", "sha256": "a" * 64, "bytes": 111}
        self.assertFalse(h.same_original(s3, dict(s3, version_id="new")))
        self.assertFalse(h.same_original(s3, old))

    def test_decision_conflict_and_different_person(self):
        version = {"person_id": "first", "state": "historical"}
        with self.assertRaises(ValueError):
            h.decide(version, "second", "approved", {})
        h.decide(version, "first", "held", {})
        with self.assertRaises(ValueError):
            h.decide(version, "first", "approved", {})

    def test_nested_decisions_and_missing_rows(self):
        self.assertEqual(
            list(h.decisions({"groups": [{"decisions": [1, 2]}, {"decisions": [3]}]})), [1, 2, 3]
        )
        self.assertEqual(list(h.decisions({"decisions": [1]})), [1])
        with self.assertRaises(ValueError):
            list(h.decisions({"groups": [], "decisions": [1]}))

    def test_registry_collision_cannot_overwrite_an_identity(self):
        out = h.Records()
        out.add("person", "kenaz")
        with self.assertRaises(ValueError):
            out.add("person", "kenaz")

    def test_incomplete_history_and_changed_decision_are_rejected(self):
        from pathlib import Path
        from tempfile import TemporaryDirectory
        from unittest.mock import patch

        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            with self.assertRaisesRegex(ValueError, "incomplete"):
                h.Source(root)
            file = root / h.APPROVAL
            file.parent.mkdir(parents=True)
            file.write_bytes(b"{}")
            with (
                patch.object(h, "BASELINE", h.digest(h.encode({}))),
                self.assertRaisesRegex(ValueError, "decision"),
            ):
                h.Source(root)

    def test_frozen_checkpoint(self):
        from pathlib import Path

        root = Path(h.__file__).resolve().parents[2]
        if not (root / h.PORTRAITS / "ledger.json").exists():
            self.skipTest("Full checkpoint requires a Guide checkout with the portrait ledger")
        result = h.compile_history(h.Source(root))
        self.assertEqual(
            h.digest(h.encode(result)),
            "66b94687f8a92e97a9160b38ebd4dd093ab2320f2d25d8a4ccdcadc6c8b62cba",
        )
        rows = {r["id"]: r for r in result["records"]}
        self.assertEqual(rows["version:matred/adult/v001"]["state"], "held")
        self.assertEqual(rows["person:matred"]["approved_version"], "version:matred/adult/v002")
        self.assertEqual(rows["version:simeon/adult/v001"]["state"], "historical")
        self.assertEqual(rows["assignment:isaac"]["state"], "spent-no-original")
        self.assertTrue(rows["person:isaac"]["approved_version"])
        self.assertIsNone(rows["person:kenaz-father-of-othniel"]["approved_version"])
        self.assertTrue(rows["person:zur-king-of-midian"]["identity_hold"])
        approved = [r for r in rows.values() if r.get("decision_scope") == h.SCOPE]
        self.assertEqual(len(approved), 8)
        self.assertEqual({v["state"] for v in approved}, {"approved"})
        self.assertFalse(
            any(v.get("render_authorized") or v.get("replay_allowed") for v in rows.values())
        )
