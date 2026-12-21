"""Disposable Git history and fake AWS CLI responses only."""
import contextlib
import copy
import hashlib
import io
import json
import os
from pathlib import Path
import stat
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
import recover_s3_version as recovery
from production_asset_protocol import BUCKET, REGION, ACCOUNT

PATH = "publication/migration/351d6447/people-006.json"
KEY = "people/individuals/isaac/adult/v001/original.png"
SCOPE = "20261220-numbers-test"
PAYLOAD = b"private recovery fixture"
SHA = hashlib.sha256(PAYLOAD).hexdigest()
VERSION = "-opaque.Version+/="
REAL = subprocess.check_output


class OwnerRecoveryTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        home = self.home = Path(tmp.name)/"owner"
        repo = self.repo = home/"guide"
        repo.mkdir(parents=True)
        env = patch.dict(os.environ, {"PATH":os.environ["PATH"],"HOME":str(home)}, clear=True)
        env.start()
        self.addCleanup(env.stop)
        self.addCleanup(os.chdir, Path.cwd())
        os.chdir(repo)
        self.git("init","-q","-b","main")
        self.git("config","user.email","test@example.invalid")
        self.git("config","user.name","Test")
        self.obj = dict(key=KEY,version_id=VERSION,sha256=SHA,bytes=len(PAYLOAD),
                        media_type="image/png",paths=["production/portraits/originals/isaac.png"])
        self.doc = dict(schema=1,source_commit="351d6447"+"a"*32,catalog_blob="b"*40,
                        bucket=BUCKET,objects=[self.obj])
        self.commit = self.publish(PATH,self.doc)
        self.caller = dict(Account=ACCOUNT,Arn=f"arn:aws:iam::{ACCOUNT}:user/bentlema")
        self.meta = dict(ContentLength=len(PAYLOAD),ContentType="image/png",
                         VersionId=VERSION,ServerSideEncryption="AES256")
        self.body = PAYLOAD
        self.fail = False
        self.calls = []
        mocked = patch.object(recovery.subprocess,"check_output",side_effect=self.command)
        mocked.start()
        self.addCleanup(mocked.stop)

    def git(self,*args):
        return REAL(["git",*args],text=True).strip()

    def publish(self,path,doc):
        meta = Path(path)
        meta.parent.mkdir(parents=True,exist_ok=True)
        meta.write_text(json.dumps(doc))
        self.git("add",path)
        self.git("commit","-qm","metadata")
        self.git("update-ref","refs/remotes/origin/main","HEAD")
        return self.git("rev-parse","HEAD")

    def command(self,args,**kwargs):
        if args[0] == "git":
            return REAL(args,**kwargs)
        self.assertEqual(args[:8],["aws","--profile","admin","--region",REGION,
                                   "--no-cli-pager","--output","json"])
        self.assertEqual(kwargs["stderr"],subprocess.DEVNULL)
        self.assertNotIn("AWS_ENDPOINT_URL",kwargs["env"])
        self.calls.append(args[9])
        if args[8:] == ["sts","get-caller-identity"]:
            return json.dumps(self.caller).encode()
        self.assertEqual(args[8:10],["s3api","get-object"])
        self.assertEqual(args[10:14],["--bucket",BUCKET,"--expected-bucket-owner",ACCOUNT])
        self.assertEqual(args[14:17],["--key",self.obj["key"],"--version-id="+VERSION])
        self.assertEqual(len(args),18)
        out = Path(args[-1])
        self.assertFalse(out.exists())
        self.assertEqual(out.parent.parent,self.home)
        self.assertEqual(stat.S_IMODE(out.parent.stat().st_mode),0o700)
        out.write_bytes(self.body)
        if self.fail:
            raise subprocess.CalledProcessError(1,args,stderr=b"private error body")
        return json.dumps(self.meta).encode()

    def test_pinned_version_outside_git(self):
        Path(PATH).write_text("Uncommitted changes are ignored")
        os.environ["AWS_ENDPOINT_URL"] = "https://example.invalid"
        out = recovery.recover(self.commit,PATH,KEY)
        self.assertEqual(out.read_bytes(),PAYLOAD)
        self.assertEqual(stat.S_IMODE(out.stat().st_mode),0o600)
        self.assertEqual(self.calls,["get-caller-identity","get-object"])
        self.assertFalse(out.is_relative_to(self.repo))
        self.assertEqual(self.git("diff","--name-only"),PATH)
        self.assertFalse(list(self.repo.rglob("*.png")))
        self.assertNotEqual(out,recovery.recover(self.commit,PATH,KEY))

    def test_refuse_ambient_credentials_or_wrong_owner(self):
        with patch.dict(os.environ, AWS_ACCESS_KEY_ID="fixture"):
            with self.assertRaises(ValueError):
                recovery.recover(self.commit,PATH,KEY)
        self.assertEqual(self.calls,[])
        self.caller["Arn"]=f"arn:aws:iam::{ACCOUNT}:user/other"
        with self.assertRaises(ValueError):
            recovery.recover(self.commit,PATH,KEY)
        self.assertEqual(self.calls,["get-caller-identity"])

    def test_wrong_folder_unpublished_commit_and_symlink(self):
        (self.home/".git").mkdir()
        with self.assertRaises(ValueError):
            recovery.recover(self.commit,PATH,KEY)
        (self.home/".git").rmdir()
        self.git("commit","-qm","unpublished","--allow-empty")
        with self.assertRaises(subprocess.CalledProcessError):
            recovery.recover(self.git("rev-parse","HEAD"),PATH,KEY)
        Path(PATH).unlink()
        Path(PATH).symlink_to("/missing")
        self.git("add",PATH)
        self.git("commit","-qm","link")
        self.git("update-ref","refs/remotes/origin/main","HEAD")
        with self.assertRaises(ValueError):
            recovery.recover(self.git("rev-parse","HEAD"),PATH,KEY)
        self.assertEqual(self.calls,[])

    def test_wrong_bucket_missing_ambiguous_or_null_version(self):
        for doc in (dict(self.doc,bucket="other"),dict(self.doc,objects=[]),
                    dict(self.doc,objects=[self.obj]*2),
                    dict(self.doc,objects=[dict(self.obj,version_id="null")])):
            with self.assertRaises(ValueError):
                recovery.recover(self.publish(PATH,doc),PATH,KEY)
        self.assertEqual(self.calls,[])

    def test_mismatch_or_partial_read_leaves_no_output(self):
        for field,value in (("VersionId","other"),("ContentType","image/jpeg"),
                            ("ServerSideEncryption","aws:kms"),("ContentLength",1),
                            ("data",b"x"*len(PAYLOAD)),("data",b"x")):
            with self.subTest(field=field), patch.dict(self.meta):
                self.calls.clear()
                if field=="data":
                    self.body=value
                else:
                    self.meta[field]=value
                with self.assertRaises(ValueError):
                    recovery.recover(self.commit,PATH,KEY)
                self.assertEqual(self.calls,["get-caller-identity","get-object"])
                self.assertEqual(list(self.home.iterdir()),[self.repo])

    def test_no_latest_fallback_or_cli_error_leak(self):
        self.fail=True
        stream=io.StringIO()
        args=["recovery","--profile","admin","--commit",self.commit,"--receipt",PATH,"--key",KEY]
        with patch.object(sys,"argv",args),contextlib.redirect_stderr(stream),contextlib.redirect_stdout(stream):
            old=os.umask(0o077)
            try:
                self.assertEqual(recovery.main(),1)
            finally:
                os.umask(old)
        self.assertNotIn("private",stream.getvalue())
        self.assertEqual(self.calls,["get-caller-identity","get-object"])
        self.assertEqual(list(self.home.iterdir()),[self.repo])

    def test_production_portrait_and_comparison(self):
        original=dict(key=KEY,bucket=BUCKET,version_id=VERSION,sha256=SHA,
                      bytes=len(PAYLOAD),content_type="image/png")
        evidence=dict(original,status="verified",unversioned_head_denied=True,
                      account=ACCOUNT,region=REGION,role="VisualBibleProductionVerifier",
                      encryption="AES256",source_sha256="c"*64)
        path=f"production/portraits/{SCOPE}/receipts/isaac.json"
        portrait=dict(schema=1,person_id="isaac",dispatch_id=SCOPE+"-isaac-v1",
                      original=dict(original,backend="s3"),verification=evidence,charge_sha256="c"*64)
        out=recovery.recover(self.publish(path,portrait),path,KEY)
        self.assertEqual(out.read_bytes(),PAYLOAD)
        bad=copy.deepcopy(portrait)
        bad["verification"]["version_id"]="other"
        with self.assertRaises(ValueError):
            recovery.recover(self.publish(path,bad),path,KEY)
        path=f"production/portraits/keys/{SCOPE}/receipt.json"
        key=f"people/comparison-keys/numbers/{SCOPE}/comparison/v001/original.jpg"
        self.meta["ContentType"]="image/jpeg"
        self.obj["key"]=key
        asset=dict(original,key=key,content_type="image/jpeg",
                   verification=dict(evidence,key=key,content_type="image/jpeg"))
        asset["size"]=asset.pop("bytes")
        packet=dict(schema=1,scope=SCOPE,assets=[asset],asset_plan_sha256="c"*64)
        out=recovery.recover(self.publish(path,packet),path,key)
        self.assertEqual(out.read_bytes(),PAYLOAD)
        self.assertEqual(out.suffix,".jpg")


if __name__ == "__main__":
    unittest.main()
