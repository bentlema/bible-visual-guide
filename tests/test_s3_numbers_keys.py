import hashlib
import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
from s3_numbers_keys import build, prepare, finalize
import production_asset_protocol as protocol
import verify_production_asset as verifier
from PIL import Image


class KeyScratchTest(unittest.TestCase):
    def publish_mock_result(self, req, data, number):
        """Commit only the request and generate the actual verifier schema offline."""
        version = f"-opaque-{number}"
        vr = {"schema": 1, "purpose": "verify-production-asset", "request": req,
              "version_id": version, "issuer_commit": "d"*40, "issuer_run": 700+number,
              "ticket_sha256": "e"*64, "s3_request_id": f"REQUEST{number}"}
        path = Path("publication/production-verification-requests") / (req["request_id"]+".json")
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(vr))
        subprocess.run(["git","add",str(path)],check=True)
        subprocess.run(["git","commit","-qm","verification request"],check=True)
        run = str(800 + number)
        account = protocol.ACCOUNT
        def aws(args):
            if "get-caller-identity" in args:
                arn = f"arn:aws:sts::{account}:assumed-role/{verifier.ROLE}/verify-{run}-1"
                return json.dumps({"Account":account, "Arn":arn})
            self.assertIn("get-object",args)
            self.assertIn("--version-id="+version,args)
            Path(args[-1]).write_bytes(data)
            return json.dumps({"VersionId":version, "ServerSideEncryption":"AES256",
                               "ContentType":req["content_type"], "ContentLength":len(data)})
        with patch("verify_production_asset.subprocess") as commands:
            commands.check_output.side_effect = aws
            commands.run.return_value = subprocess.CompletedProcess([], 254, stderr=b"AccessDenied")
            evidence = verifier.verify(vr, {"GITHUB_RUN_ID":run})
        evidence.update(verification_commit=subprocess.check_output(
            ["git","rev-parse","HEAD"],text=True).strip(),
            verification_request_sha256=hashlib.sha256(path.read_bytes()).hexdigest())
        return {"verification_request":vr,"evidence":evidence}

    def test_all_ten_derived_files_outside_git(self):
        old=Path.cwd()
        with tempfile.TemporaryDirectory() as tmp:
            repo=Path(tmp)/"repo";repo.mkdir()
            scratch=Path(tmp)/"scratch";scratch.mkdir()
            out=Path(tmp)/"output"
            scope="20261220-numbers-test"
            rows={f"person-{i}":{"person_id":f"person-{i}","name":f"Person {i}","reference":"Numbers 1:1"} for i in range(8)}
            for i,person in enumerate(rows):
                Image.new("RGB",(108,144),(i*20,50,100)).save(scratch/(person+".png"))
            try:
                os.chdir(repo)
                subprocess.run(["git","init","-q","-b","main"],check=True)
                subprocess.run(["git","config","user.name","Test"],check=True)
                subprocess.run(["git","config","user.email","test@example.invalid"],check=True)
                def member(scope,base,row,scratch,source):
                    person=row["person_id"]
                    src=scratch/(person+".png")
                    data=src.read_bytes()
                    sha=hashlib.sha256(data).hexdigest()
                    original={"backend":"s3","key":f"people/individuals/{person}/adult/v001/original.png","sha256":sha,"bytes":len(data)}
                    record=dict(row,original=original)
                    return record,dict(record,original={"path":str(src),"sha256":sha,"bytes":len(data)})
                with patch("s3_numbers_keys.legacy.roster",return_value=rows), patch("s3_numbers_keys.local_member",side_effect=member):
                    plan=build(scope,"a"*40,scratch,out)
                from verify_s3_sheet import verify_pixels
                items = [member(scope,None,row,scratch,None)[1] for row in rows.values()]
                verify_pixels(items, out)
                with self.assertRaises(ValueError):
                    verify_pixels(items[::-1], out)
                with self.assertRaises(ValueError):
                    verify_pixels([dict(items[0], name="Wrong label"), *items[1:]], out)
                for filename in ("comparison.jpg", "preview.png", "person-0-key.png"):
                    target = out/filename
                    data = target.read_bytes()
                    target.write_bytes(data[:-1])
                    with self.assertRaises(ValueError):
                        verify_pixels(items, out)
                    target.write_bytes(data)
                obj=json.loads(plan.read_text())
                self.assertEqual(len(obj["assets"]),10)
                self.assertEqual(len(list(out.iterdir())),10)
                self.assertEqual(list(repo.rglob("*.png")),[])
                self.assertEqual(list(repo.rglob("*.jpg")),[])
                self.assertNotIn(str(scratch),plan.read_text())
                subprocess.run(["git","add",str(plan)],check=True)
                subprocess.run(["git","commit","-qm","review plan"],check=True)
                commit=subprocess.check_output(["git","rev-parse","HEAD"],text=True).strip()
                evidence_dir=scratch/"evidence"
                evidence_dir.mkdir()
                expected=[]
                for n,x in enumerate(obj["assets"]):
                    asset_id=x["key"].split("/")[-3]
                    request=prepare(scope,asset_id,out,commit,scratch/(asset_id+".json"))
                    ext=Path(x["key"]).suffix
                    data=(out/(asset_id+ext)).read_bytes()
                    pair=self.publish_mock_result(json.loads(request.read_bytes()), data, n)
                    (evidence_dir/(asset_id+".json")).write_text(json.dumps(pair))
                    expected.append(pair["evidence"])
                first=evidence_dir/"person-0-key.json"
                pair=json.loads(first.read_text())
                for field,value in (("unexpected",{"private":"omit"}),("region","us-east-1"),
                                    ("issuer_run",799),("bytes",float(expected[0]["bytes"])),
                                    ("source_sha256","a"*64),("ticket_sha256","a"*64),
                                    ("content_type","image/jpeg"),("verification_run",True)):
                    with self.subTest(field=field):
                        changed=dict(pair,evidence=dict(pair["evidence"],**{field:value}))
                        first.write_text(json.dumps(changed))
                        with self.assertRaises(ValueError):
                            finalize(scope,evidence_dir)
                        self.assertFalse((plan.parent/"receipt.json").exists())
                first.write_text(json.dumps(pair))
                saved=json.loads(finalize(scope,evidence_dir).read_bytes())
                self.assertEqual([a["verification"] for a in saved["assets"]],expected)
                self.assertEqual(list(repo.rglob("*.png")),[])
                self.assertEqual(list(repo.rglob("*.jpg")),[])
            finally:
                os.chdir(old)


if __name__=="__main__":
    unittest.main()
