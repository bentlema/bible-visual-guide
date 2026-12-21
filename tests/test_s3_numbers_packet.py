import copy
import sys
import unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
from s3_numbers_packet import storage, verify_record
from production_asset_protocol import ACCOUNT, BUCKET


class AdapterTests(unittest.TestCase):
    def setUp(self):
        s=storage("20261220-numbers-test","anak","adult",1)
        self.charge={"person_id":"anak","dispatch_id":"test","storage":s}
        o={"backend":"s3","bucket":BUCKET,"key":s["key"],"version_id":".opaque",
           "bytes":123,"sha256":"a"*64,"content_type":"image/png"}
        e={"status":"verified","role":"VisualBibleProductionVerifier","account":ACCOUNT,
           "encryption":"AES256","unversioned_head_denied":True,"bucket":BUCKET,
           "key":o["key"],"version_id":o["version_id"],"bytes":o["bytes"],"sha256":o["sha256"],
           "content_type":o["content_type"],"verification_commit":"b"*40,
           "verification_request_sha256":"c"*64,"verification_run":123}
        self.record={"schema":1,"person_id":"anak","dispatch_id":"test","profile_version":1,
                     "owner_review":"pending","original":o,"verification":e}

    def test_s3_original(self):
        self.assertEqual(verify_record(self.charge,self.record),self.record["original"])
        self.assertNotIn("path",self.record["original"])

    def test_mismatched_verifier_or_version(self):
        for field,value in (("role","VisualBibleAssetWorker"),("version_id","wrong"),
                            ("unversioned_head_denied",False),("bytes",124),("sha256","b"*64)):
            v=copy.deepcopy(self.record);v["verification"][field]=value
            with self.assertRaises(ValueError): verify_record(self.charge,v)

    def test_wrong_creative_stage(self):
        for stage,version in (("../adult",1),("adult",True),("adult",0)):
            with self.assertRaises(ValueError): storage("scope","anak",stage,version)


if __name__=="__main__":
    unittest.main()

class MetadataTransactionTest(unittest.TestCase):
    def test_prepare_and_finalize_without_git_media(self):
        import hashlib
        import json
        import os
        import subprocess
        import tempfile
        from unittest.mock import patch
        from PIL import Image
        from s3_numbers_packet import source_request, finalize
        old=Path.cwd()
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp)/"repo"
            root.mkdir()
            scratch=Path(tmp)/"scratch"
            scratch.mkdir()
            try:
                os.chdir(root)
                def git(*a):
                    return subprocess.check_output(["git",*a],text=True).strip()
                git("init","-q","-b","main")
                git("config","user.name","Test")
                git("config","user.email","test@example.invalid")
                Path("README.md").write_text("test")
                git("add","-A");git("commit","-qm","base")
                scope="20261220-numbers-test";person="anak"
                base=Path("production/portraits")/scope
                charge=base/"charges/anak.json";charge.parent.mkdir(parents=True)
                s=storage(scope,person,"adult",1)
                rows={person:{"person_id":person,"prompt":"Test prompt"}}
                charge.write_text(json.dumps(dict(rows[person],scope=scope,storage=s,dispatch_id="test")))
                git("add","-A");git("commit","-qm","charge");commit=git("rev-parse","HEAD")
                image=scratch/"source.png"
                Image.new("RGB",(16,16),"white").save(image)
                with patch("s3_numbers_packet.approved_storage",return_value=s):
                    req=source_request(scope,rows,base,person,image,commit)
                    with self.assertRaises(ValueError):
                        source_request(scope,rows,base,person,Path("inside.png"),commit)
                vr={"schema":1,"purpose":"verify-production-asset","request":req,
                    "version_id":"_opaque","issuer_commit":"d"*40,"issuer_run":456,
                    "ticket_sha256":"e"*64,"s3_request_id":"REQUEST"}
                vp=Path("publication/production-verification-requests")/(req["request_id"]+".json")
                vp.parent.mkdir(parents=True);vp.write_text(json.dumps(vr))
                git("add","-A");git("commit","-qm","verify request")
                e={"status":"verified","account":ACCOUNT,"role":"VisualBibleProductionVerifier","bucket":BUCKET,
                   "encryption":"AES256","unversioned_head_denied":True,"key":s["key"],
                   "version_id":vr["version_id"],"bytes":req["size"],"sha256":req["sha256"],"content_type":"image/png",
                   "source_commit":commit,"source_sha256":req["source_sha256"],"request_id":req["request_id"],
                   "issuer_commit":vr["issuer_commit"],"issuer_run":vr["issuer_run"],"ticket_sha256":vr["ticket_sha256"],
                   "verification_commit":git("rev-parse","HEAD"),"verification_request_sha256":hashlib.sha256(vp.read_bytes()).hexdigest(),
                   "verification_run":789}
                es=scratch/"mock-verified-evidence.json";es.write_text(json.dumps(e))
                receipt=finalize(scope,rows,base,person,vp,es)
                self.assertEqual(json.loads(receipt.read_text())["original"]["key"],s["key"])
                self.assertEqual(list(root.rglob("*.png")),[])
                self.assertEqual(git("status","--porcelain"),"?? production/portraits/"+scope+"/receipts/")
            finally:
                os.chdir(old)
