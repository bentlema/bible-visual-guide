import unittest
import json
from verify_asset_request import CONTEXT,validate

RID="32955ea4-bcb6-4da1-972b-c332e8e38ba7"
PATH=f"publication/verification-requests/{RID}.json"
REQ={"schema":1,"purpose":"verify-test-image","request_id":RID,"version_id":"Test.1",
     "size":4725725,"sha256":"a"*64}

class TestRequest(unittest.TestCase):
    def test_valid(self):
        self.assertEqual(validate(PATH,json.dumps(REQ).encode(),CONTEXT),REQ)
    def test_wrong_context(self):
        for key in CONTEXT:
            with self.assertRaises(ValueError):
                validate(PATH,json.dumps(REQ).encode(),dict(CONTEXT,**{key:"wrong"}))
    def test_bad_data(self):
        for k,v in [("size",True),("size",0),("size",20*1024*1024+1),("request_id","wrong"),("version_id","null"),
                    ("version_id","--foo"),("sha256","invalid"),("purpose","production"),("key","people/asset.png")]:
            with self.subTest(key=k), self.assertRaises(ValueError):
                validate(PATH,json.dumps(dict(REQ,**{k:v})).encode(),CONTEXT)
    def test_path(self):
        with self.assertRaises(ValueError):
            validate("production/verification.json",json.dumps(REQ).encode(),CONTEXT)
    def test_duplicates(self):
        with self.assertRaises(ValueError):
            validate(PATH,b'{"schema":1,"schema":1}',CONTEXT)
