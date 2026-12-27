"""Offline failure injection. No service access, signed tickets or production actions."""
import copy
import io
import json
from pathlib import Path
import sys
import unittest
import uuid
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import transaction_recovery as tr
from series_policy import Packet


class RecoveryTests(unittest.TestCase):
    def setUp(self):
        self.scope = "20261227-joshua-fixture"
        people = [f"p{i}" for i in range(8)]
        group = dict(scope=self.scope, release_sha256="a" * 64,
                     members=[[person, "adult", 1] for person in people])
        self.packet = Packet(self.scope, dict(schema=1, decision="approved",
                             purpose="read-verified-originals", packets=[group]))
        self.sources = {p: "e" * 40 for p in people}
        assets = []
        issued, verified = [], []
        for i, stem in enumerate((*people, *self.packet.FILES)):
            ext = "jpg" if stem == "comparison" else "png"
            key = f"people/comparison-keys/joshua/{self.scope}/{stem}/v001/original.{ext}"
            sha = tr.digest(stem.encode())
            if i < 8:
                asset = dict(kind="portrait", scope=self.scope, person_id=stem,
                             stage_id="adult", creative_version=1)
            else:
                asset = dict(kind="comparison", packet_id=self.scope, book="joshua",
                             asset_id=stem, creative_version=1)
                assets.append(dict(key=key, size=1, sha256=sha))
            uid = str(uuid.uuid4())
            issued.append(dict(schema=1, purpose="production-asset-upload", request_id=uid,
                               nonce="a" * 64, source_commit="e" * 40, sha256=sha, size=1,
                               asset=asset, content_type="image/jpeg" if ext == "jpg" else "image/png"))
            verified.append(dict(request_id=uid, sha256=sha, key=key, status="verified", bytes=1,
                                 version_id=str(i), verification_run=i + 10, issuer_run=i + 100,
                                 verification_commit=f"{i + 10:040x}", issuer_commit=f"{i + 100:040x}"))
        self.plan = json.dumps(dict(packet_id=self.scope, assets=assets,
                                    members=[dict(person_id=p) for p in people])).encode()
        for req in issued:
            req["source_sha256"] = tr.digest(self.plan)
        self.data = dict(scope=self.scope, schema=1, guide_head="a" * 40,
                         publisher_head="b" * 40, manifest_sha256="c" * 64, history_complete=True,
                         unresolved=[], read_ids=[str(uuid.uuid4())], issued=issued, verified=verified)
        self.requests = dict(enumerate(issued))
        self.receipts = {f"p{i}.json": dict(verification=e) for i, e in enumerate(verified[:8])}
        self.receipts["receipt.json"] = dict(assets=[dict(verification=e) for e in verified[8:]])
        for obj, name in ((tr.producer, "verify_saved"), (tr.series_sheet, "check_plan"),
                          (tr.review_backlog, "review")):
            self.enterContext(patch.object(obj, name))
        self.enterContext(patch.object(tr.producer, "verified_request",
                          side_effect=lambda e: (dict(request=issued[int(e["version_id"])]), e)))
        self.enterContext(patch.object(Path, "read_bytes",
                          lambda p: json.dumps(self.receipts[p.name]).encode()))

    def prefix(self, n):
        doc = copy.deepcopy(self.data)
        for field in ("issued", "verified"):
            doc[field] = doc[field][:n]
        return doc

    def run_check(self, n, *, doc=None, charged=8, saved=8, planned=True, closed=False):
        return tr.reconcile(self.packet, (charged, saved, self.sources, {}),
                            doc or self.prefix(n), {i: self.requests[i] for i in range(n)},
                            self.plan if planned else None, closed)

    def test_authenticated_boundaries(self):
        for i, stem in enumerate(self.packet.FILES):
            self.assertEqual(self.run_check(8 + i), ("restore_checkpoint", stem))
        self.assertEqual(self.run_check(18), ("check_final_receipt", None))
        self.assertEqual(self.run_check(18, closed=True), ("complete", None))
        self.receipts["receipt.json"]["assets"].pop()
        with self.assertRaises(tr.Hold):
            self.run_check(18, closed=True)

    def test_charge_and_read_interruption(self):
        for n in (0, 2, 4, 6, 8):
            doc = dict(self.prefix(n), read_ids=[])
            action, _ = self.run_check(n, doc=doc, saved=n, charged=n, planned=False)
            self.assertEqual(action, "check_pair_admission" if n < 8 else "check_read_preflight")
        for n, reason in ((2, "Preserve private PNGs"), (3, "missing receipt")):
            with self.assertRaisesRegex(tr.Hold, reason):
                self.run_check(n, doc=dict(self.prefix(n), read_ids=[]), saved=2, charged=4, planned=False)
        with self.assertRaisesRegex(tr.Hold, "Read already"):
            self.run_check(8, planned=False)
        with self.assertRaisesRegex(tr.Hold, "Missing read"):
            self.run_check(10, doc=dict(self.prefix(10), read_ids=[]))

    def test_incomplete_and_ambiguous_histories(self):
        for doc in (self.prefix(15), dict(self.prefix(16), issued=self.prefix(17)["issued"]),
                    dict(self.prefix(16), issued=list(reversed(self.prefix(16)["issued"])))):
            with self.assertRaises(tr.Hold):
                self.run_check(16, doc=doc)
        for k in ("verification_run", "version_id", "issuer_commit", "request_id"):
            doc = self.prefix(16)
            doc["verified"][15][k] = doc["verified"][14][k]
            with self.assertRaises(tr.Hold):
                self.run_check(16, doc=doc)
        with patch.object(tr.producer, "git", side_effect=[tr.producer.REQUESTS + "old.json",
                                                         "D\t" + tr.producer.REQUESTS + "old.json"]):
            with self.assertRaisesRegex(tr.Hold, "append-only"):
                tr.guide_requests(self.packet)

    def test_snapshot_identity_and_truncation(self):
        def check(doc):
            tr.validate_snapshot(doc, self.scope, "a" * 40, "b" * 40, "c" * 64)
        check(self.data)
        for key, value in (("history_complete", False), ("unresolved", ["staged"]),
                           ("guide_head", "0" * 40), ("publisher_head", "0" * 40),
                           ("read_ids", self.data["read_ids"] * 2), ("manifest_sha256", "0" * 64),
                           ("scope", "wrong"), ("unexpected", True)):
            with self.assertRaises(tr.Hold):
                check(dict(self.data, **{key: value}))

    def test_malformed_private_input_stays_private(self):
        with patch.object(sys, "argv", ["probe", self.scope, "--publisher-head", "b" * 40]), \
                patch.object(sys, "stdin") as source, patch.object(sys, "stdout", io.StringIO()) as out:
            source.buffer = io.BytesIO(b'{"untrusted": "private", "untrusted": "private"}')
            self.assertEqual(tr.main(), 2)
            self.assertNotIn("private", out.getvalue())
            self.assertEqual(json.loads(out.getvalue())["action"], "hold")
