from concurrent.futures import Future
from hashlib import sha256
from pathlib import Path
import sys
import tempfile
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from portrait_batch_claimants import BatchClaimants
from portrait_pair_controller import ForegroundOperations, PairController


class Services:
    validate_return = staticmethod(ForegroundOperations.validate_return)

    def __init__(self):
        self.futures = {}
        self.saved = []

    def preflight(self, slot, person):
        return "fresh"

    def charge(self, slot, person, evidence):
        return person, {"dispatch": person}

    def preflight_after_charge(self, slot, person, evidence, charge, row):
        assert person == charge == row["dispatch"]

    def submit_once(self, slot, person, charge, row):
        self.futures[person] = Future()
        return self.futures[person]

    def finish(self, person):
        data = person.encode()
        self.futures[person].set_result(dict(dispatch=person, original_bytes=data,
            bytes=len(data), sha256=sha256(data).hexdigest(), outcome="original-returned",
            origin_url="https://example.invalid/qualification"))

    def save_return(self, person, charge, row, siblings, path, reply):
        assert path.read_bytes() == reply["original_bytes"] and person not in siblings
        self.saved.append(person)


class PairControllerTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        lists = {slot: [slot + str(i) for i in range(5)] for slot in ("a", "b")}
        broker = BatchClaimants(Path(temp.name) / "claims", lists)
        claims = {slot: broker.claim(slot, broker.issue(slot)) for slot in lists}
        self.ops = Services()
        self.controller = PairController(lists, claims, self.ops)

    def test_reversed_returns(self):
        for i in range(5):
            for slot in ("a", "b"):
                self.controller.dispatch(slot)
            for slot in ("b", "a"):
                self.ops.finish(slot + str(i))
                self.controller.settle(slot)
        self.assertEqual(self.ops.saved, [slot + str(i) for i in range(5) for slot in ("b", "a")])

    def test_unknown_return_freezes_both_slots_and_preserves_sibling(self):
        self.controller.dispatch("a")
        self.controller.dispatch("b")
        self.ops.futures["a0"].set_exception(TimeoutError())
        self.ops.finish("b0")
        with self.assertRaises(TimeoutError):
            self.controller.settle("a")
        self.controller.settle("b")
        with self.assertRaisesRegex(ValueError, "suspended"):
            self.controller.dispatch("b")
        self.assertEqual(self.ops.saved, ["b0"])
