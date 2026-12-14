from concurrent.futures import ThreadPoolExecutor
import hashlib
from pathlib import Path
import sys
import tempfile
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from portrait_batch_claimants import BatchClaimants


class BatchTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name) / "returns"
        self.lists = {"left": tuple("abcde"), "right": tuple("fghij")}
        self.broker = BatchClaimants(self.root, self.lists)

    def test_reject_overlap_and_restart(self):
        with self.assertRaises(ValueError):
            BatchClaimants(self.root, {"left": "abcde", "right": "efghi"})
        with self.assertRaises(FileExistsError):
            BatchClaimants(self.root, self.lists)

    def test_racing_claim_and_cross_slot(self):
        token = self.broker.issue("left")
        self.broker.issue("right")
        with self.assertRaises(ValueError):
            self.broker.claim("right", token)
        with ThreadPoolExecutor(2) as pool:
            results = [pool.submit(self.broker.claim, "left", token) for _ in range(2)]
        self.assertEqual(sum(r.exception() is None for r in results), 1)
        with self.assertRaises(ValueError):
            self.broker.issue("left")

    def test_order_digest_and_reversed_returns(self):
        a, b = [self.broker.claim(slot, self.broker.issue(slot)) for slot in self.lists]
        data = b"fixture"
        digest = hashlib.sha256(data).hexdigest()
        right = b.stage("f", data, digest)
        for person, pin in [("f", digest), ("b", digest), ("a", "wrong")]:
            with self.assertRaises(ValueError):
                a.stage(person, data, pin)
        left = a.stage("a", data, digest)
        self.assertNotEqual(left.parent, right.parent)
        with self.assertRaises(ValueError):
            a.stage("a", data, digest)
        with self.assertRaises(ValueError):
            a.acknowledge("a", "wrong")
        a.acknowledge("a", digest)
        a.stage("b", data, digest)
        self.assertEqual(left.read_bytes(), data)
