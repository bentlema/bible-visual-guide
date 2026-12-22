"""Release-driven portrait transactions. Never generate, sign or upload here."""
import json
from datetime import datetime, timezone
from pathlib import Path
import secrets
import subprocess
import sys
import uuid

import numbers_packet as legacy
import new_book_portraits as transactions
import series_protocol as protocol
import verify_series_asset as verifier
import packet_history
from series_policy import Packet, digest
from series_protocol import require, parse, target
from s3_numbers_packet import (pinned, outside_repo, storage, check_archived_recovery,
                               check_evidence, verify_record)

ACTIVE = "production/portraits/active-s3.json"
REQUESTS = "publication/production-verification-requests/"


def git(*args):
    return subprocess.check_output(["git","--no-replace-objects",*args],text=True).strip()


def load(scope):
    head = git("rev-parse","HEAD")
    def read(path):
        return pinned(Path(path),head)
    packet = Packet(scope,parse(read(ACTIVE)))
    packet.release(read)
    path = "docs/portrait-authorizations/"+scope
    auth, inputs = read(path+".json"), read(path+"-inputs.json")
    doc = parse(auth)
    require(doc["id"] == scope and doc["max_calls"] == 8 and doc["per_person"] == 1
            and doc["batch"] == [dict(book=packet.book,registry=packet.registry,ids=list(packet.PEOPLE))],
            "Authorization mismatch")
    group, = parse(inputs)["groups"]
    require([x["person_id"] for x in group] == list(packet.PEOPLE), "Roster mismatch")
    registry = read(packet.registry)
    people = parse(registry)["people"]
    rows = {}
    for row in group:
        p = row["person_id"]
        require(row["registry"] == packet.registry and row["registry_blob"] == transactions.blob(registry)
                and row["profile_pointer"] == f"/people/{p}/profile" and people[p]["profile"]["version"] == 1
                and row["name"] == people[p]["name"] and row["reference"] in people[p]["anchors"]
                and row["prompt"].strip(), "Stale profile")
        rows[p] = row
    for name in ("review","storage-plan"):
        approval = parse(read(packet.BASE+"/"+name+".json"))
        require(approval["decision"] == "approved" and approval["scope"] == scope and approval["reviewer"]
                and approval["authorization_blob"] == transactions.blob(auth)
                and approval["inputs_blob"] == transactions.blob(inputs), "Missing release review")
    require(approval["creatives"] == {p:dict(stage_id=s, creative_version=1)
             for p,s in packet.STAGES.items()}, "Changed storage plan")
    return packet, rows


def diff(commit):
    return git("diff-tree","--no-commit-id","--no-renames","--name-status","-r",commit).splitlines()


def state(packet):
    require(git("rev-parse","--is-shallow-repository") == "false", "Full commit history required")
    history = git("rev-list","--reverse","--full-history","HEAD","--",
                  packet.BASE+"/charges",packet.BASE+"/receipts").splitlines()
    return packet_history.replay([(rev,diff(rev)) for rev in history], packet)


def route(packet, person):
    return storage(packet.SCOPE,person,packet.STAGES[person],1)


def record(packet, rows, person, stamp):
    require(datetime.fromisoformat(stamp).utcoffset() == timezone.utc.utcoffset(None),"UTC required")
    row = rows[person]
    return dict(row,scope=packet.SCOPE,dispatch_id=f"{packet.SCOPE}-{person}-v1",
                charged_at=stamp,prompt_sha256=digest(row["prompt"].encode()),storage=route(packet,person))


def prepare(packet, rows, first, second, *, write=False):
    require(git("rev-parse","HEAD") == git("rev-parse","origin/main")
            and not git("status","--porcelain","--untracked-files=all"),"Refresh clean main")
    charged,saved,_,_ = state(packet)
    base = Path(packet.BASE)
    require(charged == saved and charged in (0,2,4,6)
            and packet.PEOPLE[charged:charged+2] == (first,second),"Pair unavailable")
    check_archived_recovery()
    blocked = legacy.excluded(base)
    require(not blocked.intersection(rows), "Attempt or hold in another packet")
    for person in packet.PEOPLE[:saved]:
        verify_saved(base,person)
    stamp = datetime.now(timezone.utc).isoformat()
    items = [(base/"charges"/(p+".json"), transactions.encoded(record(packet,rows,p,stamp)))
             for p in (first,second)]
    if write:
        for path, raw in items:
            transactions.create(path,raw)
    return [str(path) for path,_ in items]

def verified_request(evidence):
    """Require independent connector confirmation of this exact successful run before use.

    Local checks bind the supplied result to published metadata. They cannot
    authenticate a workflow conclusion or establish the run ID on their own.
    """
    check_evidence(evidence)
    path = Path("publication/production-verification-requests") / (evidence["request_id"] + ".json")
    commit = evidence["verification_commit"]
    raw = pinned(path, commit)
    # Replay only the verifier's offline request validation against Git.
    # A later commit containing the request is not its triggering commit.
    parent = subprocess.check_output(["git", "show", "-s", "--format=%P", commit], text=True).strip()
    require(protocol.match(protocol.SHA40, parent), "Invalid verification parent")
    vr, request_digest = verifier.read_request(
        dict(verifier.CONTEXT, PUSH_BEFORE=parent, GITHUB_SHA=commit))
    require(request_digest == digest(raw), "Verification request changed")
    req = vr["request"]
    key, _ = protocol.target(req)
    # Build only the public fields. Never serialize an arbitrary evidence dictionary.
    safe = {
        "status": "verified", "account": protocol.ACCOUNT, "role": verifier.ROLE,
        "region": protocol.REGION, "bucket": protocol.BUCKET, "key": key,
        "version_id": vr["version_id"], "bytes": req["size"], "sha256": req["sha256"],
        "content_type": req["content_type"], "encryption": "AES256", "unversioned_head_denied": True,
        "request_id": req["request_id"], "source_commit": req["source_commit"],
        "source_sha256": req["source_sha256"], "issuer_commit": vr["issuer_commit"],
        "issuer_run": vr["issuer_run"], "ticket_sha256": vr["ticket_sha256"],
        "verification_run": evidence["verification_run"], "verification_commit": commit,
        "verification_request_sha256": request_digest,
    }
    require(evidence == safe, "Verifier output differs from pinned request")
    return vr, safe


def verify_saved(base, person):
    charge_path=base/"charges"/(person+".json")
    record=protocol.parse((base/"receipts"/(person+".json")).read_bytes())
    raw=charge_path.read_bytes()
    require(record["charge_sha256"] == digest(raw),"Charge digest mismatch")
    original=verify_record(protocol.parse(raw),record)
    vr, _ = verified_request(record["verification"])
    require(protocol.validate_provenance(vr["request"], raw) == original["key"],
            "Saved verification differs from charge")
    return original


def source_request(packet, rows, person, source, commit):
    scope,base=packet.SCOPE,Path(packet.BASE)
    charged,saved,sources,_=state(packet)
    require(person in packet.PEOPLE[saved:charged] and sources[person] == commit,"Spent or stale source")
    p=base/"charges"/(person+".json")
    raw=pinned(p,commit)
    require(subprocess.check_output(["git","diff-tree","--no-commit-id","-r","--diff-filter=A",
                                    "--name-only",commit,"--",str(p)],text=True).splitlines()==[str(p)],
            "Commit did not introduce charge")
    record=protocol.parse(raw)
    require(all(record[k]==v for k,v in rows[person].items())
            and not (base/"receipts"/(person+".json")).exists(),"Unexpected charge or existing receipt")
    s=route(packet,person)
    require(record["storage"]==s,"Storage plan differs from charge")
    source=outside_repo(source)
    data=source.read_bytes()
    from PIL import Image
    from io import BytesIO
    with Image.open(BytesIO(data)) as image:
        require(image.format=="PNG","Native output must be exact PNG; do not transcode")
        image.load()
    sha=digest(data)
    require(all(verify_saved(base,p.stem)["sha256"]!=sha
                for p in (base/"receipts").glob("*.json")),"Duplicate packet original")
    r={"schema":1,"purpose":"production-asset-upload","request_id":str(uuid.uuid4()),
       "nonce":secrets.token_hex(32),"sha256":sha,"size":len(data),"content_type":"image/png",
       "asset":{"kind":"portrait","scope":scope,"person_id":person,"stage_id":s["stage_id"],
                "creative_version":s["creative_version"]},"source_commit":commit,
       "source_sha256":digest(raw)}
    require(protocol.validate_provenance(r,raw)==s["key"],"Canonical route mismatch")
    return r


def finalize(packet, rows, person, verification_request, evidence):
    scope,base=packet.SCOPE,Path(packet.BASE)
    charged,saved,sources,_=state(packet)
    require(saved < charged and packet.PEOPLE[saved] == person,"Receipt out of order")
    vr, e = verified_request(protocol.parse(Path(evidence).read_bytes()))
    require(digest(Path(verification_request).read_bytes()) == e["verification_request_sha256"],
            "Incorrect verification request")
    req=vr["request"]
    require(req["asset"]["kind"]=="portrait" and req["asset"]["person_id"]==person
            and req["asset"]["scope"]==scope,"Incorrect verification subject")
    require(sources[person] == req["source_commit"] and packet.ordinal(req) == saved, "Wrong slot")
    charge_path=base/"charges"/(person+".json")
    charge_raw=pinned(charge_path,req["source_commit"])
    charged=protocol.parse(charge_raw)
    require(all(charged[k]==v for k,v in rows[person].items()),"Changed charge inputs")
    key=protocol.validate_provenance(req,charge_raw)
    record={"schema":1,"person_id":person,"profile_version":1,"dispatch_id":charged["dispatch_id"],
            "charge_sha256":digest(charge_raw),"origin_url":f"https://github.com/bentlema/bible-visual-guide/commit/{req['source_commit']}",
            "original":{"backend":"s3","bucket":protocol.BUCKET,"key":key,
                        "version_id":vr["version_id"],"bytes":req["size"],"sha256":req["sha256"],
                        "content_type":req["content_type"]},"verification":e,
            "owner_review":"pending","saved_at":datetime.now(timezone.utc).isoformat()}
    verify_record(charged,record)
    require(all(verify_saved(base,p.stem)["sha256"]!=req["sha256"]
                for p in (base/"receipts").glob("*.json")),"Duplicate packet original")
    path=base/"receipts"/(person+".json")
    transactions.create(path,transactions.encoded(record))
    return path


def validate(packet, rows, before, head):
    ROOT = Path(packet.BASE)
    PEOPLE, BASE = packet.PEOPLE, packet.BASE
    require(git("rev-parse","HEAD") == head and git("show","-s","--format=%P",head) == before,
            "Expected a single-parent push")
    changes = diff(head)
    require(1 <= len(changes) <= 2, "Wrong transaction width")
    for change in changes:
        action, name = change.split("\t")
        require(action == "A" and git("ls-tree",head,"--",name).startswith("100644 blob "),
                "Only new regular metadata")
    charged, saved, sources, starts = state(packet)
    require(0 <= saved <= charged <= 8, "Incorrect packet state")
    hashes = set()
    for i, person in enumerate(PEOPLE[:charged]):
        raw = (ROOT/"charges"/(person+".json")).read_bytes()
        obj = parse(raw)
        require(obj == record(packet,rows,person,obj["charged_at"]), "Unexpected charge")
        if starts[person] != i:
            sibling = PEOPLE[i-1]
            first = parse((ROOT/"charges"/(sibling+".json")).read_bytes())
            require(first["charged_at"] == obj["charged_at"], "Different pair timestamps")
        if i < saved:
            image = verify_saved(ROOT,person)
            receipt = parse((ROOT/"receipts"/(person+".json")).read_bytes())
            require(receipt["verification"]["source_commit"] == sources[person]
                    and image["sha256"] not in hashes, "Invalid or duplicate save")
            hashes.add(image["sha256"])
    name = changes[0].split("\t")[1]
    if name.startswith(REQUESTS):
        vr, _ = verifier.read_request(dict(verifier.CONTEXT,
                                                    PUSH_BEFORE=before,GITHUB_SHA=head))
        req = vr["request"]
        i = packet.ordinal(req)
        require(saved <= i < charged and req["source_commit"] == sources[PEOPLE[i]]
                and req["sha256"] not in hashes, "Invalid request slot")
        for other in Path(REQUESTS).glob("*.json"):
            if str(other) != name:
                previous = parse(other.read_bytes())["request"]
                require(target(previous)[0] != target(req)[0] and previous["sha256"] != req["sha256"],
                        "Repeated creative or image")
    else:
        require(name.startswith((BASE+"/charges/",BASE+"/receipts/")), "Unknown transaction")
        if name.startswith(BASE+"/charges/"):
            require(len(changes) == 2, "Expected paired charge")
            check_archived_recovery()
    print("Verified S3 metadata",charged,"charged",saved,"saved")


def main(scope, mode, *args):
    packet,rows=load(scope)
    if mode in ("charge","admit"):
        print(*prepare(packet,rows,*args,write=mode=="charge"),sep="\n")
    elif mode=="status":
        charged,saved,_,_=state(packet)
        print(scope,charged,"charged",saved,"saved",packet.PEOPLE[saved:charged])
        for p in packet.PEOPLE[:saved]:
            verify_saved(Path(packet.BASE),p)
    elif mode=="prepare-request":
        person,source,commit,output=args
        req=source_request(packet,rows,person,Path(source),commit)
        transactions.create(outside_repo(Path(output)),transactions.encoded(req))
    elif mode=="finalize":
        print(finalize(packet,rows,*args))
    elif mode=="validate":
        validate(packet,rows,*args)
    else:
        raise ValueError("Unknown mode")


if __name__=="__main__":
    main(*sys.argv[1:])
