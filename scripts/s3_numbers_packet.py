"""Metadata-only Numbers packet transactions. Never create Git artwork files."""
import argparse
import hashlib
import json
import secrets
import subprocess
import uuid
from datetime import datetime, timezone
from pathlib import Path

import numbers_packet as legacy
import production_batch as batch
import new_book_portraits as transactions
import production_asset_protocol as protocol
import verify_production_asset as verifier

require = transactions.require
PROTOCOL = Path("scripts/production_asset_protocol.py")
ADAPTER = Path("scripts/s3_numbers_packet.py")
EVIDENCE_FIELDS = {
    "status", "account", "role", "region", "bucket", "key", "version_id", "bytes", "sha256",
    "content_type", "encryption", "unversioned_head_denied", "request_id", "source_commit",
    "source_sha256", "issuer_commit", "issuer_run", "ticket_sha256", "verification_run",
    "verification_commit", "verification_request_sha256",
}


# Temporary owner limit. Keep the whole roster for ordering and identity checks
# without allowing the historical eight-call adapter to charge this packet.
QUALIFICATION = "20261221-numbers-sheth-helek"
OWNER_OVERRIDE = "Release one test portrait only, keep regular batches paused"
ROSTER = ("sheth-in-balaams-parable", "zimri-son-of-salu", "salu-father-of-zimri",
          "cozbi-daughter-of-zur", "zur-father-of-cozbi", "gilead-son-of-machir",
          "jeezer", "helek")


def qualification(scope):
    require(scope == QUALIFICATION, "Other Numbers scopes are paused")
    auth, _, _ = legacy.scope_paths(scope)
    rows = legacy.roster(scope, expected_calls=1)
    require(tuple(rows) == ROSTER and legacy.read(auth).get("owner_override") == OWNER_OVERRIDE,
            "Qualification roster or owner limit changed")
    return rows


def check_release(scope, rows, person):
    require(person == ROSTER[0] and rows == qualification(scope),
            "Only the first qualification portrait is released")


# Frozen recovery evidence. These two reconciled shards contain the six
# initial portraits and the two selected replacements for Eliasaph–Abihail.
RECOVERY_SHARDS = {
    "people-001.json": "c697580d39aa7aac92cda25e5c220c704737cae6d6eab3c8213acc9ab9f27259",
    "people-002.json": "37ffbcc4086ce853940c646fae4470bbacf9489d80047fa0c4b9bc1484f83986",
}


def check_archived_recovery():
    auth, _, base = legacy.scope_paths(legacy.RECOVERY_SCOPE)
    transactions.pinned(auth, legacy.RECOVERY_AUTH_BLOB)
    rows = legacy.roster(legacy.RECOVERY_SCOPE)
    replacements = set(legacy.replacement_authorization())
    require(replacements == set(legacy.RECOVERY_CHARGES), "Recovery decisions changed")
    media = {}
    for filename, expected in RECOVERY_SHARDS.items():
        raw = (Path("publication/migration/a9467434") / filename).read_bytes()
        require(digest(raw) == expected, "Changed historical version manifest")
        for obj in protocol.parse(raw)["objects"]:
            for name in obj["paths"]:
                media[name] = obj

    for folder, charged, saved in (
        (base, set(rows), set(rows) - replacements),
        (base / "replacements", replacements, replacements),
    ):
        for kind, expected in (("charges", charged), ("receipts", saved)):
            require({p.name for p in (folder / kind).iterdir()} == {p + ".json" for p in expected},
                    "Unexpected historical charge or receipt set")
        for person in saved:
            if person in replacements:
                legacy.validate_replacement_charge_record(base, rows, person)
            raw = (folder / "charges" / (person + ".json")).read_bytes()
            charge = protocol.parse(raw)
            receipt = legacy.read(folder / "receipts" / (person + ".json"))
            path = str(folder / "originals" / (person + ".png"))
            obj = media[path]
            require(all(charge[k] == v for k, v in rows[person].items())
                    and receipt["person_id"] == person and receipt["charge_sha256"] == digest(raw)
                    and receipt["dispatch_id"] == charge["dispatch_id"]
                    and receipt["original"]["path"] == path
                    and receipt["original"]["sha256"] == obj["sha256"]
                    and receipt["original"]["bytes"] == obj["bytes"]
                    and protocol.valid_version(obj["version_id"]),
                    "Archived portrait does not match its charge and verified version")


def digest(data):
    return hashlib.sha256(data).hexdigest()


def pinned(path, commit):
    require(protocol.match(protocol.SHA40, commit), "Invalid source commit")
    subprocess.run(["git", "merge-base", "--is-ancestor", commit, "HEAD"], check=True)
    data = path.read_bytes()
    require(subprocess.check_output(["git", "show", f"{commit}:{path}"]) == data,
            "Published metadata changed")
    return data


def outside_repo(path):
    root = Path(subprocess.check_output(["git", "rev-parse", "--show-toplevel"],
                                       text=True).strip()).resolve()
    path = path.resolve()
    require(not path.is_relative_to(root), "Private image/request scratch must be outside Git checkout")
    return path


def storage(scope, person, stage, version):
    require(protocol.match(protocol.SLUG, person) and protocol.match(protocol.SLUG, stage)
            and type(version) is int and 1 <= version <= 999, "Invalid stage/version")
    return {"backend":"s3", "key":f"people/individuals/{person}/{stage}/v{version:03d}/original.png",
            "stage_id":stage,"creative_version":version}


def approved_storage(scope, rows, base, person):
    if person == ROSTER[0]:
        check_release(scope, rows, person)
    else:
        require(scope == batch.SCOPE and rows == qualification(scope)
                and person in batch.PEOPLE[1:], "Not in the continuation")
        batch.release(lambda path: Path(path).read_bytes())
    plan = legacy.read(base / "storage-plan.json")
    auth, inputs, _ = legacy.scope_paths(scope)
    require(plan.get("schema") == 1 and plan.get("scope") == scope
            and plan.get("decision") == "approved" and bool(plan.get("reviewer"))
            and plan.get("adapter_sha256") == "c68a5b6bd20375a5a5f521f8f05f7a6302b30c42a03bcd8fb68cce78bc1cb71a"
            and plan.get("protocol_sha256") == digest(PROTOCOL.read_bytes())
            and plan.get("authorization_blob") == transactions.blob(auth.read_bytes())
            and plan.get("inputs_blob") == transactions.blob(inputs.read_bytes())
            and set(plan["creatives"]) == set(rows), "Independent S3 storage plan missing/stale")
    entry = plan["creatives"][person]
    require(entry == {"stage_id": batch.STAGES[person], "creative_version": 1}, "Unexpected creative plan")
    return storage(scope, person, entry["stage_id"], entry["creative_version"])


def check_evidence(e):
    require(isinstance(e, dict) and set(e) == EVIDENCE_FIELDS,
            "Unexpected or missing verifier fields")
    require(e["status"] == "verified" and e["role"] == verifier.ROLE
            and e["account"] == protocol.ACCOUNT and e["region"] == protocol.REGION
            and e["bucket"] == protocol.BUCKET and e["encryption"] == "AES256"
            and e["unversioned_head_denied"] is True and protocol.valid_version(e["version_id"])
            and type(e["bytes"]) is int and 0 < e["bytes"] <= protocol.MAX_SIZE
            and protocol.match(protocol.UUID4, e["request_id"])
            and all(protocol.match(protocol.SHA40, e[k]) for k in
                    ("issuer_commit", "verification_commit", "source_commit"))
            and all(protocol.match(protocol.SHA64, e[k]) for k in
                    ("sha256", "source_sha256", "ticket_sha256", "verification_request_sha256"))
            and all(type(e[k]) is int and e[k] > 0 for k in ("issuer_run", "verification_run")),
            "Invalid verifier metadata")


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


def verify_record(charge, record):
    s = charge["storage"]
    original=record["original"]
    require(record["schema"] == 1 and record["person_id"] == charge["person_id"]
            and record["dispatch_id"] == charge["dispatch_id"]
            and record["profile_version"] == 1 and record["owner_review"] == "pending"
            and original["backend"] == "s3" and original["bucket"] == protocol.BUCKET
            and original["key"] == s["key"] and original["content_type"] == "image/png"
            and protocol.valid_version(original["version_id"])
            and protocol.match(protocol.SHA64,original["sha256"])
            and type(original["bytes"]) is int and 0 < original["bytes"] <= protocol.MAX_SIZE,
            "S3 receipt differs from charge")
    evidence=record["verification"]
    check_evidence(evidence)
    require(evidence["source_sha256"] == record["charge_sha256"]
            and record["origin_url"] == f"https://github.com/bentlema/bible-visual-guide/commit/{evidence['source_commit']}"
            and all(evidence[k] == original[k] for k in
                    ("bucket", "key", "version_id", "bytes", "sha256", "content_type")),
            "Independent verification evidence missing or inconsistent")
    return original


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


def admit(scope, rows, base, person):
    require(person in batch.PEOPLE[1:], "The Sheth release is spent")
    approved_storage(scope, rows, base, person)
    check_archived_recovery()
    require(scope != legacy.RECOVERY_SCOPE and person not in legacy.RECOVERY_CHARGES,
            "No replacement/recovery path in initial S3 adapter")
    auth, inputs, _ = legacy.scope_paths(scope)
    review=legacy.read(base/"review.json")
    require(review["scope"]==scope and review["decision"]=="approved" and review["reviewer"]
            and review["authorization_blob"]==transactions.blob(auth.read_bytes())
            and review["inputs_blob"]==transactions.blob(inputs.read_bytes())
            and review["adapter_sha256"]==digest(Path(legacy.__file__).read_bytes())
            and review["legacy_adapter_sha256"]==digest(transactions.ADAPTER.read_bytes()),
            "Original independent authorization review missing/stale")
    blocked=legacy.excluded(base)
    eligible=[p for p,profile in legacy.read(legacy.REGISTRY)["people"].items()
              if "profile" in profile and p not in blocked]
    require(eligible[:8]==list(rows),"Live first eight differ from authorization")
    charged={p.stem for p in (base/"charges").glob("*.json")}
    receipts={p.stem for p in (base/"receipts").glob("*.json")}
    require(not any((base/"originals").glob("*")) and charged==receipts,
            "Mixed-storage packet or unresolved earlier charge")
    require(charged<=rows.keys() and len(charged)<len(rows)
            and charged==set(list(rows)[:len(charged)]) and person==list(rows)[len(charged)],
            "Not the next unused portrait")
    for p in receipts:
        verify_saved(base,p)
    for existing in legacy.PORTRAITS.glob("*/review.json"):
        if existing.parent==base or not legacy.re.fullmatch(r"[0-9]{8}-numbers-[a-z0-9-]+",existing.parent.name):
            continue
        other_path,_,_=legacy.scope_paths(existing.parent.name)
        ids=set(legacy.read(other_path)["batch"][0]["ids"])
        saved={p.stem for p in (existing.parent/"receipts").glob("*.json")}
        if existing.parent.name!=legacy.RECOVERY_SCOPE:
            require(ids==saved,"Another Numbers packet is unfinished")
    return approved_storage(scope,rows,base,person)


def charge(scope, rows, base, person):
    s=admit(scope,rows,base,person)
    require(subprocess.check_output(["git", "rev-parse", "--is-shallow-repository"],
                                    text=True).strip() == "false", "Full history required")
    history = subprocess.check_output(["git", "--no-replace-objects", "rev-list",
                                       "--full-history", "-1", "HEAD", "--",
                                       str(base/"charges"/(person+".json")),
                                       str(base/"receipts"/(person+".json"))])
    require(not history and person in batch.PEOPLE[1:], "This person was already attempted")
    require(subprocess.check_output(["git","rev-parse","HEAD"]).strip() ==
            subprocess.check_output(["git","rev-parse","refs/remotes/origin/main"]).strip(),
            "Refresh main before charging")
    batch.release(lambda path: pinned(Path(path), subprocess.check_output(
        ["git","rev-parse","HEAD"],text=True).strip()))
    row=rows[person]
    record=dict(row, scope=scope,dispatch_id=f"{scope}-{person}-v1",
                prompt_sha256=digest(row["prompt"].encode()),
                charged_at=datetime.now(timezone.utc).isoformat(),storage=s)
    path=base/"charges"/(person+".json")
    transactions.create(path,transactions.encoded(record))
    return path


def source_request(scope, rows, base, person, source, commit):
    p=base/"charges"/(person+".json")
    raw=pinned(p,commit)
    require(subprocess.check_output(["git","diff-tree","--no-commit-id","-r","--diff-filter=A",
                                    "--name-only",commit,"--",str(p)],text=True).splitlines()==[str(p)],
            "Commit did not introduce charge")
    record=protocol.parse(raw)
    require(all(record[k]==v for k,v in rows[person].items())
            and not (base/"receipts"/(person+".json")).exists(),"Unexpected charge or existing receipt")
    require(person != batch.PEOPLE[0], "Never request another Sheth ticket")
    s=approved_storage(scope,rows,base,person)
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


def finalize(scope, rows, base, person, verification_request, evidence):
    if scope == batch.SCOPE:
        require(person in batch.PEOPLE[1:], "Sheth is immutable")
        approved_storage(scope,rows,base,person)
    vr, e = verified_request(protocol.parse(Path(evidence).read_bytes()))
    require(digest(Path(verification_request).read_bytes()) == e["verification_request_sha256"],
            "Incorrect verification request")
    req=vr["request"]
    require(req["asset"]["kind"]=="portrait" and req["asset"]["person_id"]==person
            and req["asset"]["scope"]==scope,"Incorrect verification subject")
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


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--scope",required=True)
    sub=p.add_subparsers(dest="action",required=True)
    sub.add_parser("status")
    sub.add_parser("charge").add_argument("person")
    q=sub.add_parser("prepare-request")
    for f in ("person","source","charge_commit","output"): q.add_argument(f)
    z=sub.add_parser("finalize")
    for f in ("person","verification_request","verified_evidence"): z.add_argument(f)
    a=p.parse_args()
    rows=qualification(a.scope)
    _,_,base=legacy.scope_paths(a.scope)
    if a.action=="status":
        for person in rows:
            state = "held"
            if person in batch.PEOPLE[1:] and Path(batch.RELEASE).is_file():
                batch.release(lambda name: Path(name).read_bytes())
                state = "pending ordered preflight"
            if (base/"charges"/(person+".json")).exists(): state="charged"
            if (base/"receipts"/(person+".json")).exists():
                verify_saved(base,person);state="saved"
            print(person,state)
    elif a.action=="charge":
        print(charge(a.scope,rows,base,a.person))
    elif a.action=="prepare-request":
        out=outside_repo(Path(a.output))
        r=source_request(a.scope,rows,base,a.person,Path(a.source),a.charge_commit)
        transactions.create(out,transactions.encoded(r))
        print(out)
    else:
        print(finalize(a.scope,rows,base,a.person,a.verification_request,a.verified_evidence))


if __name__=="__main__":
    main()
