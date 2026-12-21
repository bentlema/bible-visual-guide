"""Validate an owner-pushed nonsecret test receipt and verify its exact S3 version."""
import hashlib
import json
import os
import re
import subprocess
import sys
from pathlib import Path
from verify_asset_worker import verify_staged

PATH = re.compile(r"publication/verification-requests/([0-9a-f]{8}-[0-9a-f]{4}-4[0-9a-f]{3}-[89ab][0-9a-f]{3}-[0-9a-f]{12})\.json")
CONTEXT = {"GITHUB_REPOSITORY": "bentlema/bible-visual-guide", "GITHUB_REPOSITORY_ID": "1490200644",
           "GITHUB_REPOSITORY_OWNER_ID": "4292450", "GITHUB_REF": "refs/heads/main",
           "GITHUB_EVENT_NAME": "push", "GITHUB_ACTOR": "bentlema", "GITHUB_ACTOR_ID": "4292450",
           "GITHUB_TRIGGERING_ACTOR": "bentlema", "GITHUB_RUN_ATTEMPT": "1"}

def unique_keys(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError("Duplicate metadata key")
        result[key] = value
    return result

def validate(path, raw, env):
    match = PATH.fullmatch(path)
    if not match or len(raw) > 4096 or any(env.get(k) != v for k,v in CONTEXT.items()):
        raise ValueError("Invalid path, size or event context")
    req = json.loads(raw, object_pairs_hook=unique_keys)
    if not isinstance(req, dict) or set(req) != {"schema","purpose","request_id","version_id","size","sha256"}:
        raise ValueError("Invalid fields")
    if (type(req["schema"]) is not int or req["schema"] != 1 or req["purpose"] != "verify-test-image"
        or req["request_id"] != match[1] or type(req["size"]) is not int or not 1 <= req["size"] <= 20*1024*1024
        or not isinstance(req["sha256"],str) or not re.fullmatch(r"[0-9a-f]{64}", req["sha256"])
        or not isinstance(req["version_id"],str) or req["version_id"]=="null"
        or not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9._~+/=-]{0,1023}",req["version_id"])):
        raise ValueError("Invalid receipt metadata")
    return req

def read_request(env):
    before,head=env["PUSH_BEFORE"],env["GITHUB_SHA"]
    if any(not re.fullmatch(r"[0-9a-f]{40}", v) for v in (before,head)):
        raise ValueError("Invalid commit")
    parent=subprocess.check_output(["git","rev-parse",head+"^"],text=True).strip()
    if before != parent:
        raise ValueError("Require single push commit")
    changes=subprocess.check_output(["git","diff","--name-status","--no-renames",before,head,"--"],text=True).splitlines()
    if len(changes)!=1 or not changes[0].startswith("A\t"):
        raise ValueError("Expected one new receipt")
    path=changes[0].split("\t",1)[1]
    if not PATH.fullmatch(path):
        raise ValueError("Unexpected receipt path")
    if not subprocess.check_output(["git","ls-tree",head,"--",path],text=True).startswith("100644 blob "):
        raise ValueError("Receipt must be a regular file")
    raw=subprocess.check_output(["git","show",head+":"+path])
    return validate(path,raw,env),hashlib.sha256(raw).hexdigest()

def main():
    if len(sys.argv)!=2 or sys.argv[1] not in ("validate","verify"):
        raise SystemExit("Expected validate or verify")
    req,digest=read_request(os.environ)
    if sys.argv[1]=="validate":
        print("Verified metadata request:",req["request_id"])
        return
    result=verify_staged(f"system/worker-tests/chat-intake/{req['request_id']}/image.png",
                         req["version_id"],req["sha256"],req["size"])
    result.update(request_id=req["request_id"],request_sha256=digest,source_commit=os.environ["GITHUB_SHA"])
    print(json.dumps(result,indent=2))

if __name__=="__main__":
    main()
