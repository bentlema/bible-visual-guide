import json
import os
import sys
import unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
from test_production_asset_protocol import fixture
from verify_production_asset import CONTEXT, validate


class VerificationTests(unittest.TestCase):
    def setUp(self):
        r,_,_=fixture()
        self.record={"schema":1,"purpose":"verify-production-asset","request":r,
                     "version_id":"_opaque","issuer_commit":"e"*40,"issuer_run":123,
                     "ticket_sha256":"f"*64,"s3_request_id":"REQUEST123"}
        self.path="publication/production-verification-requests/"+r["request_id"]+".json"

    def test_exact_request(self):
        self.assertEqual(validate(self.path,json.dumps(self.record).encode(),CONTEXT),self.record)

    def test_wrong_branch_or_schema(self):
        with self.assertRaises(ValueError):
            validate(self.path,json.dumps(self.record).encode(),dict(CONTEXT,GITHUB_REF="refs/heads/other"))
        self.record["version_id"]="null"
        with self.assertRaises(ValueError):
            validate(self.path,json.dumps(self.record).encode(),CONTEXT)

    def test_caller_key_disallowed(self):
        self.record["request"]["key"]="people/arbitrary"
        with self.assertRaises(ValueError):
            validate(self.path,json.dumps(self.record).encode(),CONTEXT)


if __name__=="__main__":
    unittest.main()
