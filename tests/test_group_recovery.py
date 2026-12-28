"""Round trip guide verification inputs and outputs on disposable Git histories."""
import copy
import json
from pathlib import Path
import sys
import unittest
import test_verify_review_group as fixture

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import release_preflight as pre
import review_group as groups
import series_protocol as protocol


class GroupRecovery(unittest.TestCase):
    def setUp(self):
        self.case = fixture.ReviewGroup()
        self.addCleanup(self.case.doCleanups)
        self.case.setUp()
        self.packet = fixture.group.Packet(fixture.SCOPE, protocol.parse(Path(fixture.group.ACTIVE).read_bytes()))
        self.plan = Path(fixture.PLAN).read_bytes()
        self.requests = []
        self.results = []
        self.index = {}

    def push(self, start):
        rows = [self.case.row(i) for i in range(start, min(start+4, 10))]
        items = [row["request"] for row in rows]
        group = groups.envelope(items)
        self.index[pre.TICKETS+items[0]["request_id"]+".json"] = pre.blob(groups.canonical(group))
        for row in rows:
            req = row["request"]
            key = protocol.target(req)[0]
            receipt = dict(bucket=protocol.BUCKET, key=key, sha256=req["sha256"], size=req["size"],
                           ticket_run=row["issuer_run"], encryption="AES256", s3_request_id=row["s3_request_id"],
                           version=row["version_id"], ticket_sha256=row["ticket_sha256"])
            fixture.put("uploads/" + req["asset"]["asset_id"] + ".json", receipt)
        offset, files = groups.verification_files(self.packet, protocol.parse(self.plan), self.plan,
                                  self.case.source, group, rows[0]["issuer_commit"], rows[0]["issuer_run"],
                                  Path("uploads"))
        self.assertEqual(offset, start)
        self.assertEqual(list(map(protocol.parse, files.values())), rows)
        for path in Path("uploads").iterdir():
            path.unlink()
        event = self.case.push(start, rows)
        for row, sha in fixture.group.read_group(event):
            req = row["request"]
            self.requests.append(req)
            self.results.append(dict(status="verified", account=protocol.ACCOUNT, region=protocol.REGION,
                role=fixture.group.single.ROLE, bucket=protocol.BUCKET, key=protocol.target(req)[0],
                version_id=row["version_id"], bytes=req["size"], sha256=req["sha256"],
                content_type=req["content_type"], encryption="AES256", unversioned_head_denied=True,
                request_id=req["request_id"], source_commit=req["source_commit"], source_sha256=req["source_sha256"],
                issuer_run=row["issuer_run"], issuer_commit=row["issuer_commit"], ticket_sha256=row["ticket_sha256"],
                verification_run=110+start, verification_commit=event["GITHUB_SHA"], verification_request_sha256=sha))

    def test_all_members_and_mixed_runs(self):
        for start, end in ((0,4), (4,8), (8,10)):
            self.push(start)
            self.assertEqual(groups.replay(self.plan, self.requests, self.results),
                             self.packet.FILES[end] if end < 10 else None)
        for key in ("ticket_sha256","issuer_run","verification_run","version_id","verification_request_sha256"):
            rows = copy.deepcopy(self.results)
            rows[4][key] = rows[1][key]
            with self.subTest(key=key), self.assertRaises(ValueError):
                groups.replay(self.plan, self.requests, rows)
        with self.assertRaises(ValueError):
            groups.replay(self.plan, self.requests[:-1], self.results[:-1])

    def test_private_envelope_and_slot_authentication(self):
        self.push(0)
        originals = [self.case.row(i)["request"] for i in range(8)]
        for item in originals:
            self.index[pre.TICKETS+item["request_id"]+".json"] = pre.blob(pre.encoded(item))
        items = originals + self.requests
        data = dict(issued=[item["request_id"] for item in items], verified=[{} for _ in items])
        def restore():
            return pre.restore(self.packet, data, dict(enumerate(items)), self.index, grouped=True)
        self.assertEqual(restore()["issued"], items)
        items[-1]["nonce"] = "f"*64
        with self.assertRaises(pre.recovery.Hold):
            restore()

    def test_no_partial_group(self):
        for count in (1,2,3,5,6,7,9,11):
            with self.assertRaises(ValueError):
                groups.blocks(count)
