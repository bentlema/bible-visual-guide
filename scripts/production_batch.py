"""Finite successor to the single Sheth release. Use an identical trusted publisher copy."""
from hashlib import sha256
from production_asset_protocol import parse, require, target

SCOPE = "20261221-numbers-sheth-helek"
BASE = "production/portraits/" + SCOPE
KEYS = "production/portraits/keys/" + SCOPE
RELEASE = BASE + "/batch-release.json"
RELEASE_SHA = "1bca39673e07fe8b7aa0c2d910191fa239da0245697b65020fab30cd16f91f3c"
PEOPLE = ("sheth-in-balaams-parable", "zimri-son-of-salu", "salu-father-of-zimri",
          "cozbi-daughter-of-zur", "zur-father-of-cozbi", "gilead-son-of-machir",
          "jeezer", "helek")
STAGES = dict(zip(PEOPLE, ["adult"] * 5 + ["mature-adult"] * 3))
FILES = tuple(p + "-key" for p in PEOPLE) + ("comparison", "preview")


def digest(raw):
    return sha256(raw).hexdigest()


def release(read):
    try:
        raw = read(RELEASE)
    except (KeyError, FileNotFoundError) as exc:
        raise ValueError("No approved successor release") from exc
    require(digest(raw) == RELEASE_SHA, "No matching approved batch release")
    doc = parse(raw)
    require(doc["scope"] == SCOPE and doc["carry"] == PEOPLE[0]
            and doc["new_portraits"] == list(PEOPLE[1:]) and doc["derived"] == list(FILES)
            and type(doc["max_new_calls"]) is int and doc["max_new_calls"] == 7
            and type(doc["per_person"]) is int and doc["per_person"] == 1
            and doc["decision"] == "approved", "Unexpected batch bounds")
    for path, expected in doc["pins"].items():
        require(digest(read(path)) == expected, "Changed batch input: " + path)
    return doc


def ordinal(req):
    """The original Sheth route occupies slot zero forever."""
    target(req)
    a = req["asset"]
    require(a["creative_version"] == 1, "No revisions")
    if a["kind"] == "portrait":
        p = a["person_id"]
        require(a["scope"] == SCOPE and p in STAGES and a["stage_id"] == STAGES[p],
                "Not a reviewed creative")
        return PEOPLE.index(p)
    name = a["asset_id"]
    require(a["packet_id"] == SCOPE and name in FILES
            and req["content_type"] == ("image/jpeg" if name == "comparison" else "image/png"),
            "Unapproved comparison output")
    return len(PEOPLE) + FILES.index(name)
