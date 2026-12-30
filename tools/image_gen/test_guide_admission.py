"""Exercise the independent admission preview without any access to AWS."""

import unittest
from pathlib import Path

import guide_admission as admission


def person(pid="kenaz", version=None, hold=None):
    return {
        "kind": "person",
        "id": "person:" + pid,
        "origin": "genesis",
        "occurrences": {"genesis": {"profile": {"status": "candidate pending owner review"}}},
        "identity_hold": hold,
        "render_authorized": False,
        "versions": [version] if version else [],
        "approved_version": version,
    }


def original():
    return {
        "kind": "version",
        "id": "version:kenaz/adult/v001",
        "person_id": "kenaz",
        "stage_id": "adult",
        "creative_version": 1,
        "state": "approved",
        "decision": {"sha256": "a" * 64, "path": "approval.json"},
        "original": {
            "bucket": "fixture",
            "key": "people/individuals/kenaz/adult/v001/original.png",
            "bytes": 100,
            "sha256": "b" * 64,
            "version_id": "immutable",
        },
    }


class AdmissionTest(unittest.TestCase):
    def test_tamper_stops_before_parsing(self):
        with self.assertRaisesRegex(ValueError, "digest"):
            admission.preview(b"not the operator export")

    def test_early_approval_survives_stale_profile_and_no_separate_receipt(self):
        v = original()
        data = admission.classify([person(version=v["id"]), v])
        self.assertEqual(data["genesis/kenaz"], "approved")

    def test_hold_spent_or_unresolved_is_never_a_candidate(self):
        self.assertEqual(
            admission.classify([person(hold={"reason": "open"})])["genesis/kenaz"], "identity_hold"
        )
        for kind in ("assignment", "charge", "replacement", "recovery", "retired"):
            prior = {"id": kind + ":old", "kind": kind, "person_id": "kenaz", "version": None}
            self.assertEqual(admission.classify([person(), prior])["genesis/kenaz"], "reconcile")
        v = original()
        v["state"] = "held"
        row = person(version=v["id"])
        row["approved_version"] = None
        self.assertEqual(admission.classify([row, v])["genesis/kenaz"], "reconcile")

    def test_crossed_held_or_incomplete_approval_fails_closed(self):
        v = original()
        p = person(version=v["id"])
        for diff in (
            {"state": "held"},
            {"person_id": "other"},
            {"decision": {}},
            {"original": dict(v["original"], version_id="null")},
        ):
            with self.assertRaises(ValueError):
                admission.classify([p, dict(v, **diff)])
        for records in ([p], [p, p, v], [person(), v], [p, v, v]):
            with self.assertRaises(ValueError):
                admission.classify(records)

    def test_alias_is_not_a_second_candidate(self):
        p = person()
        p["occurrences"]["joshua"] = {"profile_ref": "genesis-v1.json#/people/kenaz"}
        self.assertEqual(admission.classify([p]), {"genesis/kenaz": "candidate"})
        p["occurrences"]["joshua"]["profile_ref"] = "genesis-v1.json#/people/different"
        with self.assertRaises(ValueError):
            admission.classify([p])

    def test_real_checkpoint(self):
        root = Path(__file__).resolve().parents[2]
        if not (root / "production/portraits/ledger.json").exists():
            self.skipTest("Full history fixtures require the Guide metadata")
        import guide_history as h

        report = admission.preview(h.encode(h.compile_history(h.Source(root))))
        self.assertEqual(
            report["counts"], {"approved": 554, "identity_hold": 35, "candidate": 1, "reconcile": 0}
        )
        self.assertEqual(report["family_links"], 21)
        self.assertEqual(report["stale_profile_labels"], 219)
        self.assertFalse(report["render_authorized"])
        self.assertTrue(report["preview_only"])
        (only,) = report["candidates"]
        self.assertEqual(only["identity"], "joshua/kenaz-father-of-othniel")
        self.assertEqual(only["family_cues"][0]["relative"], "joshua/othniel-son-of-kenaz")
        self.assertEqual(only["family_cues"][0]["role"], "child")
        self.assertEqual(
            only["family_cues"][0]["approved_version"],
            "version:othniel-son-of-kenaz/mature-adult/v001",
        )
        self.assertEqual(only["family_cues"][0]["trait"], "a shallow cleft in the chin")
        self.assertNotIn("Arba", str(only))
        self.assertNotIn("prompt", only)
