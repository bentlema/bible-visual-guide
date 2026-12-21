"""Shared production upload metadata contract; no credentials or image bytes."""
import hashlib
import json
import re
import urllib.request

ACCOUNT = "123082034440"
REGION = "us-west-2"
BUCKET = f"bible-visual-guide-assets-{ACCOUNT}-{REGION}-an"
SHA40 = re.compile(r"[0-9a-f]{40}")
SHA64 = re.compile(r"[0-9a-f]{64}")
UUID4 = re.compile(r"[0-9a-f]{8}-[0-9a-f]{4}-4[0-9a-f]{3}-[89ab][0-9a-f]{3}-[0-9a-f]{12}")
SLUG = re.compile(r"[a-z0-9]+(?:-[a-z0-9]+)*")
VERSION = re.compile(r"[A-Za-z0-9._~+/=-]{1,1024}")
MAX_SIZE = 20 * 1024 * 1024
FIELDS = {"schema", "purpose", "request_id", "nonce", "sha256", "size",
          "content_type", "asset", "source_commit", "source_sha256"}


def require(ok, msg):
    if not ok:
        raise ValueError(msg)


def match(pattern, value):
    return isinstance(value, str) and pattern.fullmatch(value) is not None


def pairs(items):
    obj = {}
    for k, v in items:
        require(k not in obj, "Duplicate JSON key")
        obj[k] = v
    return obj


def parse(data):
    return json.loads(data, object_pairs_hook=pairs)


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
        require(re.fullmatch(r"[0-9]{8}-numbers-[a-z0-9-]+", a["scope"]),
                "Initial production scope is Numbers")
        return (f"people/individuals/{a['person_id']}/{a['stage_id']}/{version}/original.png",
                f"production/portraits/{a['scope']}/charges/{a['person_id']}.json")
    if a.get("kind") == "comparison":
        require(set(a) == {"kind","book","packet_id","asset_id","creative_version"}
                and a["book"] == "numbers"
                and all(match(SLUG, a[k]) and len(a[k]) <= 120 for k in ("packet_id","asset_id"))
                and req["content_type"] in ("image/png","image/jpeg"), "Invalid comparison route")
        ext = {"image/png":"png","image/jpeg":"jpg"}[req["content_type"]]
        return (f"people/comparison-keys/numbers/{a['packet_id']}/{a['asset_id']}/{version}/original.{ext}",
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
                and isinstance(record.get("dispatch_id"), str)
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


def load_provenance(req):
    _, path = target(req)
    # Public, pinned metadata only. Never accept a caller-supplied URL or path.
    url = f"https://raw.githubusercontent.com/bentlema/bible-visual-guide/{req['source_commit']}/{path}"
    with urllib.request.urlopen(url, timeout=20) as response:
        require(response.geturl() == url and response.status == 200, "Unexpected source response")
        raw = response.read(512 * 1024 + 1)
    return validate_provenance(req, raw)


def valid_version(value):
    return match(VERSION, value) and value != "null"


def signature_matches(data, content_type):
    return (data.startswith(b"\x89PNG\r\n\x1a\n") if content_type == "image/png" else
            data.startswith(b"\xff\xd8\xff") if content_type == "image/jpeg" else False)
