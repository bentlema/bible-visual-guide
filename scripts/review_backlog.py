"""Rebuild the owner inbox and separate production lanes from guide records.

Read-only. Neither this report nor a receipt authorizes production or likeness use.
"""
import argparse
import json
from pathlib import Path

from series_policy import Packet, digest
from series_protocol import parse, require
from series_producer import ACTIVE
from portrait_four import state
from s3_numbers_packet import check_evidence
from sheet_checkpoint import expected

ROOT = Path("production/portraits")


def read(path):
    return parse(path.read_bytes())


def pending(folder, members, files):
    """Only an explicit, exact original decision removes someone from the inbox."""
    approved = set()
    decided = set()
    people = {m["person_id"]: m for m in members}
    for path in sorted(folder.glob("owner-decisions*.json")):
        doc = read(path)
        evidence = doc["evidence"]
        require(evidence["owner"] == "Mark Bentley" and evidence["quote"].strip(),
                "Missing owner evidence")
        # The retired pilot used two separate reviews before this format.
        pilot = folder.name == "20261221-numbers-sheth-helek" and digest(path.read_bytes()) in {
            "944bdbf8b52aeeb301e618ce7790d4a15e4ea13ae356427e3dc73eb19b714bc7",
            "2e14ca31eb8312dcf0077706f24ef846cffcaab0cd7c84135cd5c4c9ef1ba5e4",
        }
        if not pilot:
            require(evidence["sheet_sha256"] == files["comparison.jpg"]["sha256"]
                    and evidence["preview_sha256"] == files["preview.png"]["sha256"],
                    "Decision belongs to another sheet")
        for row in doc["decisions"]:
            person = row["person_id"]
            member = people[person]
            require(person not in decided and row["original"] == member["original"]
                    and all(row["receipt"][k] == member["receipt"][k] for k in ("path", "sha256")),
                    "Duplicate or stale decision")
            decided.add(person)
            if row["decision"] == "owner_approved_likeness":
                approved.add(person)
    if (folder / "owner-hold.json").exists():
        approved.difference_update(x["person_id"] for x in read(folder / "owner-hold.json")["decisions"])
    return [p for p in people if p not in approved]


def review(folder):
    raw = (folder / "asset-plan.json").read_bytes()
    plan = parse(raw)
    files = expected(raw)
    receipt = read(folder / "receipt.json")
    require(receipt["scope"] == folder.name == plan["packet_id"]
            and receipt["asset_plan_sha256"] == digest(raw)
            and receipt["source_commit"] == plan["source_commit"]
            and receipt["members"] == plan["members"], "Changed packet")
    for item, saved in zip(files.values(), receipt["assets"], strict=True):
        v = saved["verification"]
        check_evidence(v)
        require(all(saved[k] == value for k, value in item.items())
                and all(saved[k] == v[k] for k in
                        ("key", "bucket", "version_id", "content_type", "sha256"))
                and v["bytes"] == saved["size"] and v["source_sha256"] == digest(raw),
                "Unverified review asset")
    return dict(scope=folder.name, pending=pending(folder, plan["members"], files),
                receipt=str(folder / "receipt.json"),
                comparison_sha256=files["comparison.jpg"]["sha256"],
                preview_sha256=files["preview.png"]["sha256"])


def backlog():
    # A new active release must never hide older reviews.
    inbox = []
    for plan in sorted((ROOT / "keys").glob("*/asset-plan.json")):
        path = plan.parent / "receipt.json"
        if path.exists():
            row = review(path.parent)
            if row["pending"]:
                inbox.append(row)
    return inbox


def lanes(manifest, progress):
    packets = [Packet(item["scope"], manifest) for item in manifest["packets"]]
    require(packets, "Empty release")
    result = dict(reconcile=[], originals=[], publication=[])
    for packet in packets:
        charged, saved, closed = progress(packet)
        require(0 <= saved <= charged <= 8 and (not closed or saved == 8), "Invalid state")
        if not closed:
            lane = "reconcile" if charged != saved else "publication" if saved == 8 else "originals"
            result[lane].append(packet.SCOPE)
    return result


def progress(packet):
    packet.release(lambda name: Path(name).read_bytes())
    charged, saved, _, _ = state(packet)
    return charged, saved, (Path(packet.KEYS) / "receipt.json").is_file()


def summary(rows):
    print("## Portraits awaiting owner review")
    print()
    print(f"{len(rows)} sheets, {sum(len(row['pending']) for row in rows)} pending portraits")
    for row in rows:
        print()
        print(f"- {row['scope']} ({len(row['pending'])}/8 pending)")
        print("  " + ", ".join(row["pending"]))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--summary", action="store_true")
    if parser.parse_args().summary:
        summary(backlog())
    else:
        print(json.dumps(dict(work=lanes(read(Path(ACTIVE)), progress),
                              awaiting_owner=backlog()), indent=2))
