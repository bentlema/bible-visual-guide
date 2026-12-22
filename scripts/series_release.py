"""Freeze reviewed metadata for one to three ordered sheets. No remote writes."""
from pathlib import Path
import sys
import numbers_packet as legacy
from new_book_portraits import blob, encoded, create
from series_policy import Packet, digest
from series_protocol import require, parse, book, match, SLUG
from series_producer import ACTIVE, git

TOOLS = ("series_policy series_producer series_sheet series_protocol verify_series_asset "
         "numbers_packet new_book_portraits s3_pair packet_history s3_numbers_packet "
         "production_asset_protocol verify_production_asset verify_s3_sheet new_book_portrait_keys "
         "portrait_key series_release").split()


def freeze(scopes, reviewer):
    require(1 <= len(scopes) <= 3 and reviewer.strip(), "Require reviewed sheets")
    manifest = dict(schema=1, purpose="read-verified-originals", decision="approved", packets=[])
    pending = {}
    seen = set()
    for scope in scopes:
        name = book(scope)
        base = Path("production/portraits")/scope
        auth_path = Path("docs/portrait-authorizations")/(scope+".json")
        inputs_path = auth_path.with_name(scope+"-inputs.json")
        auth, inputs = [parse(p.read_bytes()) for p in (auth_path,inputs_path)]
        group, = auth["batch"]
        rows, = inputs["groups"]
        registry = Path(f"art-direction/character-registry/{name}-v1.json")
        data = parse(registry.read_bytes())
        source = Path(data["source"]["path"])
        require(digest(source.read_bytes()) == data["source"]["sha256"], "Changed Scripture")
        ids = group["ids"]
        require(auth["id"] == inputs["scope"] == scope and group["registry"] == str(registry)
                and group["book"] == name and len(ids) == len(set(ids)) == 8
                and ids == [x["person_id"] for x in rows] and auth["max_calls"] == 8
                and auth["per_person"] == 1 and auth["owner_direction"].strip()
                and not (set(ids) & (legacy.excluded(base) | seen)), "Ineligible roster")
        require(not (base/"charges").exists() and not (base/"receipts").exists(),"Spent release")
        seen.update(ids)
        for row in rows:
            p = row["person_id"]
            person = data["people"][p]
            require(match(SLUG,p) and row["registry_blob"] == blob(registry.read_bytes())
                    and row["registry"] == str(registry) and row["profile_pointer"] == f"/people/{p}/profile"
                    and row["name"] == person["name"] and person["profile"]["version"] == 1
                    and row["reference"] in person["anchors"] and row["prompt"].strip()
                    and match(SLUG,auth["stages"][p]), "Profile or prompt mismatch")
        common = dict(scope=scope, decision="approved", reviewer=reviewer,
                      authorization_blob=blob(auth_path.read_bytes()), inputs_blob=blob(inputs_path.read_bytes()))
        review = base/"review.json"
        storage = base/"storage-plan.json"
        def sha(path):
            return digest(Path(path).read_bytes())
        pending[review] = encoded(dict(common, adapter_sha256=sha("scripts/numbers_packet.py"),
            legacy_adapter_sha256=sha("scripts/new_book_portraits.py"),
            scope_of_review="Eligibility, roster, prompt, Scripture and metadata only. Likeness pending."))
        pending[storage] = encoded(dict(common,schema=1,adapter_sha256=sha("scripts/series_producer.py"),
            protocol_sha256=sha("scripts/series_protocol.py"),
            creatives={p:dict(stage_id=auth["stages"][p],creative_version=1) for p in ids}))
        paths = [auth_path,inputs_path,registry]+[Path("scripts")/(t+".py") for t in TOOLS]
        pins = {str(path):sha(path) for path in paths}
        pins.update({str(p):digest(pending[p]) for p in (review,storage)})
        release = dict(schema=1,scope=scope,decision="approved",new_portraits=ids,per_run_ceiling=24,
                       max_new_calls=8,per_person=1,pins=pins,
                       derived=[p+"-key" for p in ids]+["comparison","preview"])
        raw=encoded(release)
        pending[base/"batch-release.json"]=raw
        manifest["packets"].append(dict(scope=scope,release_sha256=digest(raw),
                                      members=[[p,auth["stages"][p],1] for p in ids]))
    for scope in scopes:
        Packet(scope,manifest)
    for path,raw in pending.items():
        create(path,raw)
    return encoded(manifest)


if __name__ == "__main__":
    # Only stage the result after matching private release review.
    sys.stdout.buffer.write(freeze(sys.argv[2:],sys.argv[1]))
