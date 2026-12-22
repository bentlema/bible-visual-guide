"""One checked release snapshot shared by the guide and private signer."""
import hashlib
from series_protocol import book, parse, require, match, SLUG, SHA64, target


def digest(raw):
    return hashlib.sha256(raw).hexdigest()


class Packet:
    def __init__(self, scope, manifest):
        self.SCOPE = scope
        self.book = book(scope)
        self.registry = f"art-direction/character-registry/{self.book}-v1.json"
        self.BASE = f"production/portraits/{scope}"
        self.KEYS = f"production/portraits/keys/{scope}"
        self.RELEASE = self.BASE + "/batch-release.json"
        packets = manifest["packets"]
        require(manifest["decision"] == "approved" and manifest["schema"] == 1
                and manifest["purpose"] == "read-verified-originals" and 1 <= len(packets) <= 3
                and len({x["scope"] for x in packets}) == len(packets), "Invalid active roster")
        seen = set()
        for item in packets:
            require(len(item["members"]) == 8 and match(SHA64, item["release_sha256"]), "Incomplete set")
            for person, stage, version in item["members"]:
                require(match(SLUG, person) and match(SLUG, stage) and person not in seen
                        and type(version) is int and version == 1, "Duplicate or unsupported creative")
                seen.add(person)
        selected, = [x for x in packets if x["scope"] == scope]
        self.sha = selected["release_sha256"]
        self.STAGES = {p:s for p,s,_ in selected["members"]}
        self.PEOPLE = tuple(self.STAGES)
        self.FILES = tuple(p+"-key" for p in self.PEOPLE) + ("comparison", "preview")

    def release(self, read):
        raw = read(self.RELEASE)
        require(digest(raw) == self.sha, "Release digest mismatch")
        doc = parse(raw)
        require(doc["scope"] == self.SCOPE and doc["decision"] == "approved"
                and doc["new_portraits"] == list(self.PEOPLE) and not doc.get("carry")
                and doc["derived"] == list(self.FILES) and doc["max_new_calls"] == 8
                and doc["per_run_ceiling"] == 24 and type(doc["per_person"]) is int
                and doc["per_person"] == 1, "Wrong scope or ceiling")
        prefix = "docs/portrait-authorizations/" + self.SCOPE
        require({prefix+".json",prefix+"-inputs.json",self.registry,self.BASE+"/review.json",
                 self.BASE+"/storage-plan.json","scripts/series_protocol.py","scripts/series_producer.py",
                 "scripts/series_policy.py","scripts/verify_series_asset.py","scripts/series_sheet.py"}
                <= doc["pins"].keys(), "Missing required pins")
        for path, sha in doc["pins"].items():
            require(digest(read(path)) == sha, "Changed release input: " + path)
        return doc

    def ordinal(self, req):
        target(req)
        a = req["asset"]
        require(a["creative_version"] == 1, "No replacement")
        if a["kind"] == "portrait":
            p = a["person_id"]
            require(a["scope"] == self.SCOPE and self.STAGES.get(p) == a["stage_id"], "Unreleased portrait")
            return self.PEOPLE.index(p)
        name = a["asset_id"]
        require(a["packet_id"] == self.SCOPE and name in self.FILES
                and req["content_type"] == ("image/jpeg" if name == "comparison" else "image/png"),
                "Unreleased output")
        return 8 + self.FILES.index(name)
