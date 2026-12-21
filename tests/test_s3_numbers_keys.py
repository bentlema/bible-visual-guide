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
from s3_numbers_keys import build
from PIL import Image


class KeyScratchTest(unittest.TestCase):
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
                obj=json.loads(plan.read_text())
                self.assertEqual(len(obj["assets"]),10)
                self.assertEqual(len(list(out.iterdir())),10)
                self.assertEqual(list(repo.rglob("*.png")),[])
                self.assertEqual(list(repo.rglob("*.jpg")),[])
                self.assertNotIn(str(scratch),plan.read_text())
            finally:
                os.chdir(old)


if __name__=="__main__":
    unittest.main()
