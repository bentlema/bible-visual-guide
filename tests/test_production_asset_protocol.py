import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import copy
import hashlib
import json
import unittest
from production_asset_protocol import target, validate_provenance, valid_version, signature_matches


def fixture():
    key = "people/individuals/anak/adult/v001/original.png"
    charge = {"person_id":"anak","scope":"20261220-numbers-test","dispatch_id":"test",
              "storage":{"backend":"s3","key":key,"stage_id":"adult","creative_version":1}}
    raw = json.dumps(charge).encode()
    req = {"schema":1,"purpose":"production-asset-upload","request_id":"01234567-1234-4321-8123-123456789abc",
           "nonce":"b"*64,"sha256":"c"*64,"size":1024,"content_type":"image/png",
           "asset":{"kind":"portrait","scope":"20261220-numbers-test","person_id":"anak",
                    "stage_id":"adult","creative_version":1},"source_commit":"d"*40,
           "source_sha256":hashlib.sha256(raw).hexdigest()}
    return req,raw,key


class ProtocolTests(unittest.TestCase):
    def test_portrait(self):
        r,raw,key=fixture()
        self.assertEqual(target(r)[0],key)
        self.assertEqual(validate_provenance(r,raw),key)

    def test_empty_dispatch_rejected_even_with_matching_digest(self):
        req, raw, _ = fixture()
        raw = json.dumps(dict(json.loads(raw), dispatch_id="  ")).encode()
        req["source_sha256"] = hashlib.sha256(raw).hexdigest()
        with self.assertRaises(ValueError):
            validate_provenance(req, raw)

    def test_wrong_stage_or_version(self):
        original,raw,_=fixture()
        for field,value in (("stage_id","child"),("creative_version",2)):
            r=copy.deepcopy(original);r["asset"][field]=value
            with self.assertRaises(ValueError): validate_provenance(r,raw)

    def test_unsafe_paths_and_formats(self):
        original,_,_=fixture()
        for field,value in (("person_id","../test"),("stage_id","x/y"),("creative_version",True),("scope","unrelated")):
            r=copy.deepcopy(original);r["asset"][field]=value
            with self.assertRaises(ValueError): target(r)
        r=copy.deepcopy(original);r["content_type"]="image/jpeg"
        with self.assertRaises(ValueError): target(r)

    def test_comparison(self):
        r,_,_=fixture()
        r.update(content_type="image/jpeg",asset={"kind":"comparison","book":"numbers",
                 "packet_id":"20261220-numbers-test","asset_id":"comparison","creative_version":1})
        key=target(r)[0]
        raw=json.dumps({"packet_id":"20261220-numbers-test","assets":[{"key":key,"size":r["size"],
                       "sha256":r["sha256"],"content_type":r["content_type"]}]}).encode()
        r["source_sha256"]=hashlib.sha256(raw).hexdigest()
        self.assertEqual(validate_provenance(r,raw),key)
        r["size"]+=1
        with self.assertRaises(ValueError): validate_provenance(r,raw)

    def test_opaque_s3_version(self):
        for x in (".abc","_abc","8.XYZ","a+/="): self.assertTrue(valid_version(x))
        for x in ("","null","abc\n",None): self.assertFalse(valid_version(x))

    def test_signature(self):
        self.assertTrue(signature_matches(b"\x89PNG\r\n\x1a\n","image/png"))
        self.assertTrue(signature_matches(b"\xff\xd8\xff","image/jpeg"))
        self.assertFalse(signature_matches(b"bad","image/png"))


if __name__=="__main__":
    unittest.main()
