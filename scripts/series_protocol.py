"""Book-aware routes. The pilot protocol remains immutable."""
from production_asset_protocol import (ACCOUNT, REGION, BUCKET, SHA40, SHA64, UUID4, SLUG,
    MAX_SIZE, FIELDS, match, parse, require, valid_version, signature_matches)
import re
import hashlib


def book(scope):
    require(match(SLUG, scope) and len(scope) <= 120 and
            re.fullmatch(r"[0-9]{8}-[a-z0-9]+-[a-z0-9-]+", scope), "Invalid scope")
    return scope.split("-")[1]


def target(req):
    require(isinstance(req, dict) and set(req) == FIELDS, "Unexpected request fields")
    require(type(req["schema"]) is int and req["schema"] == 1
            and req["purpose"] == "production-asset-upload", "Invalid request schema")
    require(match(UUID4, req["request_id"]) and match(SHA64, req["nonce"])
            and match(SHA64, req["sha256"]) and match(SHA40, req["source_commit"])
            and match(SHA64, req["source_sha256"])
            and type(req["size"]) is int and 0 < req["size"] <= MAX_SIZE,
            "Invalid request identity or digest")
    a = req["asset"]
    require(isinstance(a, dict) and type(a.get("creative_version")) is int
            and 1 <= a["creative_version"] <= 999, "Invalid creative version")
    version = f"v{a['creative_version']:03d}"
    if a.get("kind") == "portrait":
        require(set(a) == {"kind", "scope", "person_id", "stage_id", "creative_version"}
                and all(match(SLUG, a[k]) and len(a[k]) <= 120 for k in ("scope","person_id","stage_id"))
                and req["content_type"] == "image/png", "Invalid portrait route")
        book(a["scope"])
        return (f"people/individuals/{a['person_id']}/{a['stage_id']}/{version}/original.png",
                f"production/portraits/{a['scope']}/charges/{a['person_id']}.json")
    if a.get("kind") == "comparison":
        require(set(a) == {"kind","book","packet_id","asset_id","creative_version"}
                and a["book"] == book(a["packet_id"])
                and all(match(SLUG, a[k]) and len(a[k]) <= 120 for k in ("packet_id","asset_id"))
                and req["content_type"] in ("image/png","image/jpeg"), "Invalid comparison route")
        ext = {"image/png":"png","image/jpeg":"jpg"}[req["content_type"]]
        return (f"people/comparison-keys/{a['book']}/{a['packet_id']}/{a['asset_id']}/{version}/original.{ext}",
                f"production/portraits/keys/{a['packet_id']}/asset-plan.json")
    raise ValueError("Unsupported asset kind")


def validate_provenance(req, raw):
    key, path = target(req)
    require(len(raw) <= 512 * 1024
            and hashlib.sha256(raw).hexdigest() == req["source_sha256"], "Provenance digest")
    record = parse(raw)
    a = req["asset"]
    if a["kind"] == "portrait":
        require(record.get("person_id") == a["person_id"] and record.get("scope") == a["scope"]
                and isinstance(record.get("dispatch_id"), str) and record["dispatch_id"].strip()
                and record.get("storage") == {"backend":"s3","key":key,
                    "stage_id":a["stage_id"],"creative_version":a["creative_version"]},
                "Charge does not authorize canonical storage key")
    else:
        matches = [x for x in record.get("assets", []) if x.get("key") == key]
        require(record.get("packet_id") == a["packet_id"] and len(matches) == 1
                and matches[0] == {"key":key,"sha256":req["sha256"],"size":req["size"],
                                   "content_type":req["content_type"]},
                "Comparison plan does not pin exact asset")
    return key


