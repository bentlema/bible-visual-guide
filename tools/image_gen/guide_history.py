"""Compile a non-rendering history snapshot from the paused Guide plus one decision."""

import argparse
import json
import os
import re
from collections import Counter
from hashlib import sha256
from pathlib import Path

GUIDE = "8c7dedcabb49df553b56542a2ec112ed81a05d3b"
PORTRAITS = "production/portraits"
REGISTRY = "art-direction/character-registry"
AUTH = "docs/portrait-authorizations"
SCOPE = "20261229-joshua-king-of-jokneam-of-carmel-othniel-son-of-kenaz"
APPROVAL = f"{PORTRAITS}/keys/{SCOPE}/owner-decisions.json"
DECISION_SHA = "ce63b922239c3ff79a2a8d50abdc8ae343834cac66be8c29f18b1e42a72e7fd4"
BASELINE = "c43ecd0a03336ef0091dc33faaeabaf31ee0876a639fdad52d75a30647d35cb3"
BOOKS = ("genesis", "exodus", "leviticus", "numbers", "deuteronomy", "joshua")
INPUTS = (
    "publication/migration/*/people-*.json",
    f"{REGISTRY}/*-v1.json",
    "art-direction/characters/*/v*.json",
    "art-direction/continuity/*.json",
    "art-direction/reference-batches/noah-household-01/owner-decisions.json",
    f"{PORTRAITS}/ledger.json",
    f"{PORTRAITS}/exclusions.json",
    f"{PORTRAITS}/manifest.json",
    f"{PORTRAITS}/recoveries/*.json",
    f"{PORTRAITS}/reviews/bilhah-foreground-import.source.json",
    f"{PORTRAITS}/incidents/isaac-owner-recovery.json",
    f"{PORTRAITS}/incidents/20261215-genesis-recovery/source.json",
    f"{PORTRAITS}/receipts/*.json",
    f"{PORTRAITS}/2*/**/charges/*.json",
    f"{PORTRAITS}/2*/**/receipts/*.json",
    f"{PORTRAITS}/keys/*/owner-*.json",
    f"{PORTRAITS}/keys/*/receipt.json",
    f"{PORTRAITS}/keys/*/asset-plan.json",
    f"{AUTH}/*-replacement*.json",
)


def require(ok, why):
    if not ok:
        raise ValueError(why)


def encode(data):
    return json.dumps(
        data, ensure_ascii=False, sort_keys=True, separators=(",", ":"), allow_nan=False
    ).encode()


def digest(raw):
    return sha256(raw).hexdigest()


class Source:
    """Read each input once. The exact input inventory and bytes are both pinned."""

    def __init__(self, root):
        self.files = {}
        for pattern in INPUTS:
            for path in sorted(root.glob(pattern)):
                require(path.is_file() and not path.is_symlink(), "Unexpected source file")
                self.files[path.relative_to(root).as_posix()] = path.read_bytes()
        index = {p: digest(b) for p, b in self.files.items() if p != APPROVAL}
        require(digest(encode(index)) == BASELINE, "Changed or incomplete paused history")
        require(digest(self.files[APPROVAL]) == DECISION_SHA, "Wrong Jokneam–Othniel decision")

    def read(self, path):
        return json.loads(self.files[path])

    def pin(self, path):
        return {"path": path, "sha256": digest(self.files[path])}

    def checked(self, pin):
        path = pin["path"]
        raw = self.files[path]
        require(
            pin["sha256"] == digest(raw) and pin.get("bytes", len(raw)) == len(raw),
            "Changed source pin " + path,
        )
        return self.read(path)


class Records:
    def __init__(self):
        self.rows = {}

    def add(self, kind, key, **data):
        uid = kind + ":" + key
        require(uid not in self.rows, "Duplicate history row " + uid)
        self.rows[uid] = dict(id=uid, kind=kind, **data)
        return self.rows[uid]


def same_original(a, b):
    fields = ("key", "bucket", "version_id") if "key" in a else ("path",)
    return all(a.get(k) and a[k] == b.get(k) for k in (*fields, "sha256", "bytes"))


def decide(version, person, state, evidence):
    require(
        version["person_id"] == person and version["state"] == "historical",
        "Wrong identity or conflicting decision for " + person,
    )
    version.update(state=state, decision=evidence)


def decisions(doc):
    require(("groups" in doc) != ("decisions" in doc), "Ambiguous owner record")
    for group in doc.get("groups", [doc]):
        yield from group["decisions"]


def registry(src, out):
    persons = {}
    holds = {
        e["person_id"]: e
        for e in src.read(PORTRAITS + "/exclusions.json")["excluded_records"]
        if e["reason"] != "existing-revised-individual"
    }
    # Explicit separate hold from scripts/portrait_targets.py.
    holds["zur-king-of-midian"] = {
        "reason": "separate identity review",
        "source": "scripts/portrait_targets.py",
    }
    for book in BOOKS:
        path = f"{REGISTRY}/{book}-v1.json"
        book_data = src.read(path)
        out.add(
            "book",
            book,
            source=src.pin(path),
            notes=book_data["identity_notes"],
            chapters=len(book_data["chapters"]),
        )
        for pid, profile in book_data["people"].items():
            if "profile_ref" in profile:
                ref = profile["profile_ref"]
                require(
                    pid in persons and ref == persons[pid]["origin"] + "-v1.json#/people/" + pid,
                    "Stale cross-book reference " + pid,
                )
            else:
                persons[pid] = out.add(
                    "person",
                    pid,
                    origin=book,
                    occurrences={},
                    versions=[],
                    identity_hold=holds.get(pid),
                    render_authorized=False,
                )
            persons[pid]["occurrences"][book] = profile
    require(holds.keys() <= persons.keys(), "Missing identity hold")
    for path in src.files:
        if path.startswith("art-direction/characters/"):
            person = persons[path.split("/")[2]]
            person.setdefault("designs", {})[Path(path).stem] = src.read(path)
        if path.startswith("art-direction/continuity/"):
            out.add("continuity", Path(path).stem, source=src.pin(path), catalog=src.read(path))
    claims = src.read(REGISTRY + "/identity-claims-v1.json")
    out.add("identity", "claims", claims=claims["claims"], occurrences=claims["occurrences"])
    return persons


class Originals:
    """Join earlier Git path aliases and later S3 receipts to exact creative versions."""

    def __init__(self, src, out, persons):
        self.src, self.out, self.persons = src, out, persons
        self.by_path = {}
        self.by_key = {}
        for path in src.files:
            if not path.startswith("publication/migration/"):
                continue
            shard = src.read(path)
            other = []
            for obj in shard["objects"]:
                if not obj["key"].startswith("people/individuals/"):
                    other.append(obj)
                    continue
                s3 = dict(obj, bucket=shard["bucket"])
                self.add(s3, src.pin(path))
                for alias in obj["paths"]:
                    require(alias not in self.by_path, "Ambiguous original path")
                    self.by_path[alias] = obj["key"]
            if other:
                self.out.add(
                    "archive", path, bucket=shard["bucket"], source=src.pin(path), assets=other
                )

    def add(self, s3, source):
        key = s3["key"]
        match = re.fullmatch(
            r"people/individuals/([a-z0-9-]+)/([a-z0-9-]+)/v(\d{3})/original\.png", key
        )
        require(
            match
            and s3["version_id"]
            and s3["version_id"] != "null"
            and s3["bytes"] > 0
            and re.fullmatch(r"[0-9a-f]{64}", s3["sha256"]),
            "Invalid original",
        )
        pid, stage, v = match.groups()
        item = self.out.add(
            "version",
            f"{pid}/{stage}/v{v}",
            person_id=pid,
            stage_id=stage,
            creative_version=int(v),
            original=s3,
            source=source,
            state="historical",
        )
        self.by_key[key] = item
        self.persons[pid]["versions"].append(item["id"])

    def resolve(self, pid, original):
        key = original["key"] if "key" in original else self.by_path[original["path"]]
        record = self.by_key[key]
        target = record["original"]
        if "path" in original:
            target = dict(target, path=original["path"])
        require(
            record["person_id"] == pid and same_original(original, target),
            "Mismatched original " + pid,
        )
        return record

    def save(self, pid, pin):
        receipt = self.src.checked(pin)
        original = receipt["original"]
        require(receipt["person_id"] == pid, "Receipt identity mismatch")
        if "key" in original:
            verifier = receipt["verification"]
            require(
                same_original(original, verifier)
                and verifier["status"] == "verified"
                and verifier["source_sha256"] == receipt["charge_sha256"],
                "Unverified S3 original",
            )
            self.add(original, pin)
        item = self.resolve(pid, original)
        require("receipt" not in item, "Duplicate original receipt")
        item["receipt"] = pin
        return item["id"]


def assignments(src, out, originals):
    path = PORTRAITS + "/ledger.json"
    ledger = src.read(path)
    src.checked(ledger["manifest"])
    for slot, row in ledger["assignments"].items():
        pid = row.get("person_id", slot)
        version = None
        if row["state"] == "saved":
            version = originals.save(pid, row["receipt"])
            require(
                version == originals.resolve(pid, row["original"])["id"], "Changed ledger output"
            )
        out.add(
            "assignment",
            slot,
            person_id=pid,
            version=version,
            source=src.pin(path),
            dispatch=row.get("dispatch"),
            attempt=row["attempt"],
            state=row["state"],
            prior_attempt=row.get("prior_attempt"),
            assigned_at=row["authorized_at"],
            prompt=row["prompt"],
            profile=row["profile"],
            replay_allowed=False,
        )
    for key, row in ledger["retired_zero_call_assignments"].items():
        out.add("retired", key, person_id=row["person_id"], source=src.pin(path), calls=0)
    path = PORTRAITS + "/incidents/20261215-genesis-recovery/source.json"
    out.add("recovery", "genesis", source=src.pin(path), scope=src.read(path)["scope"])


def charges(src, out, originals):
    extra_path = AUTH + "/20261226-numbers-evi-ammihud-replacement-dispatch.json"
    extra = {r["person_id"]: r for r in src.read(extra_path)["dispatches"]}
    replaced = {}
    missing = {}
    for path in sorted(src.files):
        if "/charges/" not in path:
            continue
        charge = src.read(path)
        pid, dispatch = charge["person_id"], charge["dispatch_id"]
        require(
            digest(charge["prompt"].encode()) == charge["prompt_sha256"], "Changed charged prompt"
        )
        pin = src.pin(path)
        receipt = path.replace("/charges/", "/receipts/")
        version = None
        if receipt in src.files:
            saved = src.read(receipt)
            require(
                saved["charge_sha256"] == pin["sha256"] and saved["dispatch_id"] == dispatch,
                "Receipt charge mismatch",
            )
            version = originals.save(pid, src.pin(receipt))
        else:
            missing[dispatch] = (pid, pin["sha256"])
        if "replaces_dispatch_id" in charge:
            replaced[charge["replaces_dispatch_id"]] = (pid, charge["replaces_charge_sha256"])
        out.add(
            "charge",
            dispatch,
            source=pin,
            person_id=pid,
            scope=charge["scope"],
            version=version,
            replaces=charge.get("replaces_dispatch_id"),
            replay_allowed=False,
            charged_at=charge["charged_at"],
            prompt_sha256=charge["prompt_sha256"],
        )
        # These two replacement attempts retained the first charge's publication slot.
        if pid in extra:
            attempt = extra.pop(pid)
            require(
                attempt["source_sha256"] == pin["sha256"]
                and attempt["prompt_sha256"] == charge["prompt_sha256"],
                "Wrong replacement source",
            )
            out.add(
                "replacement",
                attempt["dispatch_id"],
                person_id=pid,
                source=src.pin(extra_path),
                replaces=dispatch,
                version=version,
                replay_allowed=False,
            )
    require(not extra and missing == replaced and len(missing) == 2, "Unreconciled charge")


def reviews(src, out, originals):
    for path in sorted(src.files):
        if not path.startswith(PORTRAITS + "/keys/"):
            continue
        doc = src.read(path)
        scope = path.split("/")[-2]
        if path.endswith("/receipt.json"):
            if "assets" in doc:
                plan = path.replace("/receipt.json", "/asset-plan.json")
                require(
                    src.pin(plan)["sha256"] == doc["asset_plan_sha256"]
                    and doc["members"] == src.read(plan)["members"]
                    and len(doc["assets"]) == 10,
                    "Stale sheet",
                )
                for member in doc["members"]:
                    item = originals.resolve(member["person_id"], member["original"])
                    require(item["receipt"] == member["receipt"], "Stale sheet member")
            # Retain heterogeneous legacy pages, membership and asset pins verbatim.
            out.add("sheet", scope, source=src.pin(path), receipt=doc)
        if not Path(path).name.startswith("owner-"):
            continue
        if "packet_receipt" in doc:
            sheet = src.checked(doc["packet_receipt"])
            require(sheet["scope"] == scope, "Wrong review packet")
        if path == APPROVAL:
            require(
                doc["verified_against"] == GUIDE
                and doc["evidence"]["owner"] == "Mark Bentley"
                and doc["evidence"]["sheet_sha256"] == sheet["assets"][-2]["sha256"]
                and doc["evidence"]["preview_sha256"] == sheet["assets"][-1]["sha256"]
                and [r["person_id"] for r in doc["decisions"]]
                == [m["person_id"] for m in sheet["members"]],
                "Wrong owner decision",
            )
        if "historical_version" in doc:
            former = doc["historical_version"]
            old = originals.resolve(former["person_id"], former["original"])
            require(
                old["receipt"] == former["receipt"] and old["state"] == "historical",
                "Wrong earlier version",
            )
            old.update(review_note=former["status"], earlier_decision=src.pin(path))
        for row in decisions(doc):
            pid = row["person_id"]
            item = originals.resolve(pid, row["original"])
            if "receipt" in row:
                src.checked(row["receipt"])
                require(
                    row["receipt"]["sha256"] == item["receipt"]["sha256"], "Stale approval receipt"
                )
            state = {"owner_approved_likeness": "approved", "owner_held_likeness": "held"}[
                row["decision"]
            ]
            if row.get("replacement_dispatch_id"):
                require(
                    out.rows["replacement:" + row["replacement_dispatch_id"]]["version"]
                    == item["id"],
                    "Wrong replacement",
                )
            require(
                row.get("creative_version", item["creative_version"]) == item["creative_version"]
                and row.get("stage_id", item["stage_id"]) == item["stage_id"],
                "Wrong reviewed version",
            )
            decide(item, pid, state, src.pin(path))
            item.update(decision_scope=scope, profile_version=row.get("profile_version"))
    recovery = PORTRAITS + "/recoveries/isaac.json"
    receipt = src.read(recovery)
    require(
        receipt["owner_decision"] == "approved"
        and src.checked(receipt["owner_record"])["sha256"] == receipt["original"]["sha256"],
        "Isaac recovery",
    )
    originals.save("isaac", src.pin(recovery))
    decide(originals.resolve("isaac", receipt["original"]), "isaac", "approved", src.pin(recovery))
    source = PORTRAITS + "/reviews/bilhah-foreground-import.source.json"
    evidence = src.read(source)
    claim = PORTRAITS + "/recoveries/bilhah-foreground.json"
    original = src.read(claim)["original"]
    out.add(
        "recovery",
        "bilhah",
        source=src.pin(claim),
        claim=src.read(claim)["claim"],
        version=originals.resolve("bilhah", original)["id"],
        replay_allowed=False,
    )
    require(
        evidence["owner_decision"] == "accept-exact-original"
        and all(evidence[k] == original[k] for k in ("sha256", "bytes")),
        "Bilhah recovery",
    )
    decide(originals.resolve("bilhah", original), "bilhah", "approved", src.pin(source))
    # The older household decision records both renditions. The later sheet selects v002.
    path = "art-direction/reference-batches/noah-household-01/owner-decisions.json"
    for row in src.read(path)["decisions"]:
        pid = row["character_id"]
        if pid == "household-lineup":
            continue  # Group art is outside the individual portrait register.
        old, new = [originals.resolve(pid, row[k]) for k in ("original", "preferred")]
        require(
            old["state"] == "historical" and new["state"] == "approved", "Noah preference mismatch"
        )
        old.update(preferred=new["id"], earlier_decision=src.pin(path))


def compile_history(src):
    out = Records()
    people = registry(src, out)
    originals = Originals(src, out, people)
    assignments(src, out, originals)
    charges(src, out, originals)
    reviews(src, out, originals)
    require(
        len({v["original"]["sha256"] for v in originals.by_key.values()}) == len(originals.by_key),
        "Repeated original across different creative versions",
    )
    for pid, row in people.items():
        row["versions"].sort()
        approved = [k for k in row["versions"] if out.rows[k]["state"] == "approved"]
        require(
            len(approved) == int(not row["identity_hold"] and pid != "kenaz-father-of-othniel"),
            "Ambiguous or missing decision for " + pid,
        )
        row["approved_version"] = approved[0] if approved else None
    records = [out.rows[k] for k in sorted(out.rows)]
    counts = dict(Counter(r["kind"] for r in records))
    counts.update(Counter(v["state"] for v in originals.by_key.values()))
    counts.update(
        records=len(records), identity_holds=sum(bool(v["identity_hold"]) for v in people.values())
    )
    require(
        (
            counts["person"],
            counts["version"],
            counts["approved"],
            counts["held"],
            counts["historical"],
            counts["identity_holds"],
            counts["assignment"],
            counts["charge"],
            counts["replacement"],
            counts["retired"],
        )
        == (590, 564, 554, 1, 9, 35, 378, 169, 2, 1),
        "Paused checkpoint totals do not reconcile",
    )
    return {
        "project": "visual-bible",
        "schema": 1,
        "guide_commit": GUIDE,
        "counts": counts,
        "records": records,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    os.umask(0o077)
    value = compile_history(Source(Path(__file__).resolve().parents[2]))
    raw = encode(value)
    with args.output.open("xb") as stream:
        stream.write(raw)
    print("Verified paused history", value["counts"])
    print("SHA-256", digest(raw))


if __name__ == "__main__":
    main()
