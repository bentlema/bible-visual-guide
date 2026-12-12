"""Issue 21 diagnostic tests; no production writes or native calls."""
import copy
import importlib.util
from pathlib import Path
import unittest

spec = importlib.util.spec_from_file_location(
    "portrait_recovery_preflight", Path(__file__).resolve().parents[1] / "scripts" / "portrait_recovery_preflight.py")
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)


class RecoveryPreflightTests(unittest.TestCase):
    def setUp(self):
        self.manifest = {"total": 3, "entries": [{"person_id": p} for p in ("tubalcain", "lamech", "naamah")]}
        self.ledger = {"assignments": {
            "tubalcain": {"worker": "000004", "state": "dispatched"},
            "lamech": {"worker": "000005", "state": "saved", "dispatch": "d", "proof": "p",
                       "original": {"sha256": "o"}, "receipt": {"sha256": "r"}, "run": "uuid"},
        }}

    def test_incident_isolation_is_read_only(self):
        before = copy.deepcopy(self.ledger)
        result = module.classify(self.manifest, self.ledger)
        self.assertEqual(result["unassigned"], ["naamah"])
        self.assertFalse(result["slots"]["000004"]["candidate_for_independent_recovery_review"])
        self.assertTrue(result["slots"]["000005"]["candidate_for_independent_recovery_review"])
        self.assertFalse(result["authorization"])
        self.assertEqual(self.ledger, before)

    def test_missing_receipt_is_not_a_recovery_candidate(self):
        del self.ledger["assignments"]["lamech"]["receipt"]
        result = module.classify(self.manifest, self.ledger)
        self.assertFalse(result["slots"]["000005"]["candidate_for_independent_recovery_review"])

    def test_spent_isaac_and_retired_sarah_remain_accounted_for(self):
        self.manifest["entries"].extend({"person_id": p} for p in ("isaac", "sarah"))
        self.manifest["total"] = len(self.manifest["entries"])
        self.ledger["assignments"]["isaac"] = {
            "worker": None, "state": "spent-no-original", "dispatch": "isaac-dispatch",
        }
        self.ledger["assignments"]["sarah"] = dict(self.ledger["assignments"]["lamech"])
        self.ledger["retired_zero_call_assignments"] = {
            "prior-sarah": {"person_id": "sarah", "assignment": {
                "worker": "000004", "state": "dispatched", "id": "prior-sarah",
            }},
        }
        before = copy.deepcopy(self.ledger)
        result = module.classify(self.manifest, self.ledger)
        self.assertEqual(result["unassigned"], ["naamah"])
        self.assertEqual(result["slots"]["000004"]["outstanding"], ["tubalcain"])
        self.assertFalse(result["authorization"])
        self.assertEqual(self.ledger, before)

    def test_unknown_state_fails_closed(self):
        self.ledger["assignments"]["lamech"]["state"] = "mystery"
        with self.assertRaises(ValueError):
            module.classify(self.manifest, self.ledger)

    def test_outside_manifest_fails_closed(self):
        self.ledger["assignments"]["other"] = {"worker": "000005", "state": "saved"}
        with self.assertRaises(ValueError):
            module.classify(self.manifest, self.ledger)
