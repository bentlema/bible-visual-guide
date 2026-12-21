"""Build review keys in private scratch and publish only a versioned asset plan."""
import argparse
import json
import secrets
import uuid
from pathlib import Path

import numbers_packet as legacy
import production_batch as batch
from s3_numbers_packet import approved_storage, qualification
import new_book_portraits as transactions
import production_asset_protocol as protocol
from s3_numbers_packet import digest, outside_repo, pinned, verify_saved, verified_request, require


def local_member(scope, base, row, scratch, source_commit):
    person=row["person_id"]
    receipt=base/"receipts"/(person+".json")
    charge=base/"charges"/(person+".json")
    receipt_raw=pinned(receipt,source_commit)
    charge_raw=pinned(charge,source_commit)
    original=verify_saved(base,person)
    path=scratch/(person+".png")
    data=path.read_bytes()
    require(len(data)==original["bytes"] and digest(data)==original["sha256"]
            and protocol.signature_matches(data,"image/png"),"Hydrated original differs from exact S3 version")
    record={"person_id":person,"name":row["name"],"reference":row["reference"],
            "original":original,"receipt":{"path":str(receipt),"sha256":digest(receipt_raw)},
            "charge":{"path":str(charge),"sha256":digest(charge_raw)}}
    return record,dict(record,original={"path":str(path),"bytes":len(data),"sha256":digest(data)})


def build(scope, source_commit, scratch, output):
    from PIL import Image
    from new_book_portrait_keys import labeled
    from portrait_key import render
    scratch=outside_repo(scratch)
    output=outside_repo(output)
    if scope == batch.SCOPE:
        batch.release(lambda name: pinned(Path(name),source_commit))
        rows=qualification(scope)
    else:
        rows=legacy.roster(scope)
    _,_,base=legacy.scope_paths(scope)
    require(scope!=legacy.RECOVERY_SCOPE and len(rows)==8,"Only complete first-candidate Numbers packets")
    items=[]; members=[]
    for row in rows.values():
        m,i=local_member(scope,base,row,scratch,source_commit)
        if scope == batch.SCOPE:
            expected = approved_storage(scope, rows, base, row["person_id"])
            require(m["original"]["key"] == expected["key"], "Wrong creative version")
        members.append(m);items.append(i)
    require(len({m["original"]["sha256"] for m in members})==8,"Repeated packet original")
    output.mkdir(parents=True,exist_ok=False)
    keys=[labeled(output,i) for i in items]
    w,h=max(k.width for k in keys),max(k.height for k in keys)
    sheet=Image.new("RGB",(3*w,3*h),"#faf6ed")
    for n,key in enumerate(keys):
        sheet.paste(key,((n%3)*w+(w-key.width)//2,(n//3)*h))
    sheet.save(output/"comparison.jpg",quality=95,subsampling=0,optimize=True)
    render(Path.cwd(),items,output/"preview.png")
    files=[i["person_id"]+"-key.png" for i in items]+["comparison.jpg","preview.png"]
    assets=[]
    for name in files:
        data=(output/name).read_bytes()
        mime="image/jpeg" if name.endswith(".jpg") else "image/png"
        require(protocol.signature_matches(data,mime),"Unexpected derived format")
        key=f"people/comparison-keys/numbers/{scope}/{Path(name).stem}/v001/original.{Path(name).suffix[1:]}"
        assets.append({"key":key,"size":len(data),"sha256":digest(data),"content_type":mime})
    plan={"schema":1,"packet_id":scope,"source_commit":source_commit,"members":members,"assets":assets}
    # The only Git output is a small, nonsecret plan. No scratch paths or media.
    target=Path("production/portraits/keys")/scope/"asset-plan.json"
    transactions.create(target,transactions.encoded(plan))
    return target


def prepare(scope, asset_id, output, commit, request_path):
    require(protocol.match(protocol.SLUG,asset_id),"Invalid asset ID")
    output=outside_repo(output)
    request_path=outside_repo(request_path)
    path=Path("production/portraits/keys")/scope/"asset-plan.json"
    raw=pinned(path,commit)
    plan=protocol.parse(raw)
    if scope == batch.SCOPE:
        batch.release(lambda name: pinned(Path(name),commit))
        require(asset_id in batch.FILES, "Unreleased asset")
    candidates=[x for x in plan["assets"] if x["key"].split("/")[-3]==asset_id]
    require(len(candidates)==1,"Missing or ambiguous derived asset")
    x=candidates[0]
    ext="jpg" if x["content_type"]=="image/jpeg" else "png"
    data=(output/f"{asset_id}.{ext}").read_bytes()
    require(len(data)==x["size"] and digest(data)==x["sha256"],"Derived scratch bytes changed")
    r={"schema":1,"purpose":"production-asset-upload","request_id":str(uuid.uuid4()),
       "nonce":secrets.token_hex(32),"sha256":x["sha256"],"size":x["size"],"content_type":x["content_type"],
       "asset":{"kind":"comparison","book":"numbers","packet_id":scope,"asset_id":asset_id,
                "creative_version":1},"source_commit":commit,"source_sha256":digest(raw)}
    require(protocol.validate_provenance(r,raw)==x["key"],"Derived plan mismatch")
    transactions.create(request_path,transactions.encoded(r))
    return request_path


def finalize(scope, evidence_dir):
    evidence_dir=outside_repo(evidence_dir)
    target=Path("production/portraits/keys")/scope
    raw=(target/"asset-plan.json").read_bytes()
    plan=protocol.parse(raw)
    if scope == batch.SCOPE:
        batch.release(lambda name: pinned(Path(name),plan["source_commit"]))
        require([m["person_id"] for m in plan["members"]] == list(batch.PEOPLE)
                and [a["key"].split("/")[-3] for a in plan["assets"]] == list(batch.FILES)
                and len({a["sha256"] for a in plan["assets"]}) == 10, "Incomplete comparison")
    results=[]
    for x in plan["assets"]:
        asset_id=x["key"].split("/")[-3]
        pair=protocol.parse((evidence_dir/(asset_id+".json")).read_bytes())
        require(isinstance(pair, dict) and set(pair) == {"evidence", "verification_request"},
                "Unexpected comparison evidence wrapper")
        vr, e = verified_request(pair["evidence"])
        req = vr["request"]
        require(vr == pair["verification_request"] and req["asset"]["kind"] == "comparison"
                and req["asset"]["packet_id"] == scope
                and pinned(target/"asset-plan.json",req["source_commit"])==raw
                and protocol.validate_provenance(req,raw)==x["key"],"Pinned review plan/request mismatch")
        results.append(dict(x,bucket=protocol.BUCKET,version_id=e["version_id"],verification=e))
    record={"schema":1,"scope":scope,"source_commit":plan["source_commit"],
            "asset_plan_sha256":digest(raw),"members":plan["members"],"assets":results,
            "owner_review":"pending"}
    transactions.create(target/"receipt.json",transactions.encoded(record))
    return target/"receipt.json"


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--scope",required=True)
    sub=p.add_subparsers(dest="action",required=True)
    a=sub.add_parser("build")
    for f in ("source_commit","scratch","output"):a.add_argument(f)
    b=sub.add_parser("prepare-request")
    for f in ("asset_id","output","plan_commit","request_path"):b.add_argument(f)
    c=sub.add_parser("finalize");c.add_argument("evidence_dir")
    a=p.parse_args()
    legacy.scope_paths(a.scope)
    if a.action=="build":
        print(build(a.scope,a.source_commit,Path(a.scratch),Path(a.output)))
    elif a.action=="prepare-request":
        print(prepare(a.scope,a.asset_id,Path(a.output),a.plan_commit,Path(a.request_path)))
    else:
        print(finalize(a.scope,Path(a.evidence_dir)))


if __name__=="__main__":
    main()
