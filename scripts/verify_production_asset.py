"""Verify an exact production version independently; never publish image bytes."""
import hashlib
import json
import os
import re
import subprocess
import sys
import tempfile
from pathlib import Path
from production_asset_protocol import (ACCOUNT, REGION, BUCKET, SHA40, SHA64, UUID4,
    target, parse, require, match, valid_version, validate_provenance, signature_matches)

ROLE = "VisualBibleProductionVerifier"
CONTEXT = {"GITHUB_REPOSITORY":"bentlema/bible-visual-guide","GITHUB_REPOSITORY_ID":"1490200644",
           "GITHUB_REPOSITORY_OWNER_ID":"4292450","GITHUB_REF":"refs/heads/main",
           "GITHUB_EVENT_NAME":"push","GITHUB_ACTOR":"bentlema","GITHUB_ACTOR_ID":"4292450",
           "GITHUB_TRIGGERING_ACTOR":"bentlema","GITHUB_RUN_ATTEMPT":"1"}
PATH = re.compile(r"publication/production-verification-requests/(" + UUID4.pattern + r")\.json")
FIELDS = {"schema","purpose","request","version_id","issuer_commit","issuer_run",
          "ticket_sha256","s3_request_id"}


def git(*args):
    return subprocess.check_output(["git", *args])


def validate(path, raw, env):
    m = PATH.fullmatch(path)
    require(m and len(raw) <= 8192 and all(env.get(k) == v for k,v in CONTEXT.items()),
            "Invalid event or file")
    r = parse(raw)
    require(isinstance(r,dict) and set(r) == FIELDS and type(r["schema"]) is int and r["schema"] == 1
            and r["purpose"] == "verify-production-asset"
            and match(SHA40,r["issuer_commit"]) and match(SHA64,r["ticket_sha256"])
            and type(r["issuer_run"]) is int and r["issuer_run"] > 0
            and isinstance(r["s3_request_id"],str) and re.fullmatch(r"[A-Za-z0-9]{1,128}",r["s3_request_id"])
            and valid_version(r["version_id"]), "Invalid verification metadata")
    target(r["request"])
    require(r["request"]["request_id"] == m[1], "Request identity mismatch")
    return r


def read_request(env):
    before,head=env["PUSH_BEFORE"],env["GITHUB_SHA"]
    require(match(SHA40,before) and match(SHA40,head)
            and git("show","-s","--format=%P",head).decode().strip()==before, "Require single push commit")
    changes=git("diff","--name-status","--no-renames",before,head,"--").decode().splitlines()
    require(len(changes)==1 and changes[0].startswith("A\t"), "Expected one new metadata request")
    path=changes[0].split("\t",1)[1]
    require(PATH.fullmatch(path) and git("ls-tree",head,"--",path).startswith(b"100644 blob "),
            "Invalid request path")
    raw=git("show",head+":"+path)
    r=validate(path,raw,env)
    req=r["request"]
    key,source_path=target(req)
    subprocess.run(["git","merge-base","--is-ancestor",req["source_commit"],before],check=True)
    source=git("show",req["source_commit"]+":"+source_path)
    require(validate_provenance(req,source)==key,"Source pin mismatch")
    return r,hashlib.sha256(raw).hexdigest()


def verify(r, env):
    req=r["request"]
    key,_=target(req)
    version=r["version_id"]
    def args(*a):
        return ["aws","--region",REGION,"--output","json","--no-cli-pager",*a]
    def aws(*a):
        return json.loads(subprocess.check_output(args(*a)))
    identity=aws("sts","get-caller-identity")
    expected=f"arn:aws:sts::{ACCOUNT}:assumed-role/{ROLE}/verify-{env['GITHUB_RUN_ID']}-1"
    require(identity["Account"]==ACCOUNT and identity["Arn"]==expected,"Unexpected verifier role")
    opts=["--bucket",BUCKET,"--expected-bucket-owner",ACCOUNT,"--key",key]
    # Even the verifier must not access the mutable current version.
    denied=subprocess.run(args("s3api","head-object",*opts),capture_output=True)
    require(denied.returncode!=0 and (b"(403)" in denied.stderr or b"AccessDenied" in denied.stderr),
            "Unversioned HEAD unexpectedly permitted")
    with tempfile.TemporaryDirectory() as tmp:
        dest=Path(tmp)/"exact-version"
        got=aws("s3api","get-object",*opts,"--version-id="+version,str(dest))
        require(dest.stat().st_size==req["size"] and got.get("ContentLength")==req["size"],
                "Incorrect readback length")
        data=dest.read_bytes()
        require(got.get("VersionId")==version and got.get("ServerSideEncryption")=="AES256"
                and got.get("ContentType")==req["content_type"]
                and hashlib.sha256(data).hexdigest()==req["sha256"]
                and signature_matches(data,req["content_type"]), "Readback integrity mismatch")
    return {"status":"verified","account":ACCOUNT,"role":ROLE,"region":REGION,"bucket":BUCKET,
            "key":key,"version_id":version,"bytes":req["size"],"sha256":req["sha256"],
            "content_type":req["content_type"],"encryption":"AES256","unversioned_head_denied":True,
            "request_id":req["request_id"],"source_commit":req["source_commit"],
            "source_sha256":req["source_sha256"],"issuer_commit":r["issuer_commit"],
            "issuer_run":r["issuer_run"],"ticket_sha256":r["ticket_sha256"],
            "verification_run":int(env["GITHUB_RUN_ID"])}


def main():
    require(len(sys.argv)==2 and sys.argv[1] in ("validate","verify"),"Invalid mode")
    r,digest=read_request(os.environ)
    if sys.argv[1]=="validate":
        print("Validated exact production request:",r["request"]["request_id"])
    else:
        result=verify(r,os.environ)
        result.update(verification_commit=os.environ["GITHUB_SHA"],verification_request_sha256=digest)
        print(json.dumps(result,indent=2))


if __name__=="__main__":
    main()
