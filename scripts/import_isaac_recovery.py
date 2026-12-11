#!/usr/bin/env python3
"""Import the owner-supplied Isaac PNG and reproduce the Genesis family key.

Supply the two exact files from PR #19, or omit arguments to verify the
already published recovery and reproduce all derived bytes in memory.
The caller publishes the staged files in one expected-head Git transaction.
"""
import argparse
import hashlib
import io
import json
import os
import tempfile
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

from portrait_key import verified_member
from portrait_queue import BASE, LEDGER, MANIFEST, PortraitQueue, q, verify_decodable_original

REVIEW = BASE / "reviews/af7e6f1b-4f70-832d-9747-4c66a541592a.json"
OWNER = BASE / "incidents/isaac-owner-recovery.json"
ORIGINAL = BASE / "originals/isaac.png"
RECEIPT = BASE / "recoveries/isaac.json"
KEY = BASE / "keys/isaac-family"
SPENT_ROW_SHA = "7870d466f2c6ab9b8414dab1e4b313b72d70e02e2ea2cb074c5e93dce1e05fdd"
REVIEW_SHA = "33a61b2b30a23a79066e3164326a97c367baf24f60f006c0863c5d129d709276"
OWNER_SHA = "d77e3a5a8a2c01195719fce62ac7646b8eade9e32eba47e2e5457a4af328d040"


def sha(data):
    return hashlib.sha256(data).hexdigest()


def encoded(value):
    return (json.dumps(value, ensure_ascii=False, indent=2) + "\n").encode()


def pin(path, data):
    return {"path": str(path), "bytes": len(data), "sha256": sha(data)}


def family_key(queue, members, isaac_png):
    """Paste each full-resolution portrait into its own labeled cell."""
    images = []
    for member in members:
        source = isaac_png if member["person_id"] == "isaac" else queue.file(member["original"]["path"]).read_bytes()
        q.require(sha(source) == member["original"]["sha256"], "Family portrait changed")
        with Image.open(io.BytesIO(source)) as original:
            images.append(original.convert("RGB"))
    w = max(im.width for im in images) + 32
    h = max(im.height for im in images) + 32
    cell = h + 116
    sheet = Image.new("RGB", (3 * w, 2 * cell), "#faf6ed")
    draw = ImageDraw.Draw(sheet)
    for i, (member, im) in enumerate(zip(members, images)):
        x, y = (i % 3) * w, (i // 3) * cell
        sheet.paste(im, (x + (w - im.width) // 2, y + (h - im.height) // 2))
        for label, offset, size in [(member["name"], 4, 46), (member["reference"], 64, 30)]:
            draw.text((x + w // 2, y + h + offset), label, anchor="mt",
                      fill="#24201a", font=ImageFont.load_default(size=size))
    output = io.BytesIO()
    sheet.save(output, format="JPEG", quality=94, subsampling=0)
    return output.getvalue()


def recovery_files(queue, png, owner):
    """Read all prerequisites and validate all sources before creating any files."""
    review = queue.file(REVIEW).read_bytes()
    q.require(sha(review) == REVIEW_SHA and sha(owner) == OWNER_SHA, "Review or owner evidence changed")
    evidence = json.loads(review)["isaac_recovery"]
    assignments = q.strict_json(queue.file(LEDGER))["assignments"]
    row = assignments["isaac"]
    row_hash = sha(json.dumps(row, sort_keys=True, separators=(",", ":")).encode())
    q.require(row_hash == SPENT_ROW_SHA, "Spent Isaac assignment changed")
    for key in ["incident", "independent_review", "profile", "prompt"]:
        q.require(queue.pin(row[key]["path"]) == row[key], f"Isaac {key} fingerprint differs")
    original = pin(ORIGINAL, png)
    q.require(all(evidence["original"][k] == v for k, v in original.items()), "Owner PNG differs from reviewed original")
    framed = {key: evidence["original"][key] for key in ("width", "height", "mime_type")}
    verify_decodable_original(png, framed)
    entries = {e["person_id"]: e for e in q.strict_json(queue.file(MANIFEST))["entries"]}
    entry = entries["isaac"]
    q.require(entry["profile"] == row["profile"] == evidence["profile"] and
              entry["prompt"] == row["prompt"] == evidence["reported_prompt"], "Isaac manifest pins disagree")
    receipt = {
        "schema_version": 1, "kind": "separate-owner-supplied-original", "person_id": "isaac",
        "name": entry["name"], "reference": entry["reference"], "original": original, "image": framed,
        "profile": row["profile"], "reported_prompt": row["prompt"],
        "prompt_provenance": evidence["prompt_provenance"], "owner_decision": evidence["owner_decision"],
        "owner_evidence": evidence["owner_evidence"], "source_commit": evidence["pr_head"],
        "owner_record": pin(OWNER, owner), "independent_review": pin(REVIEW, review),
        "historical_dispatch": row["dispatch"], "historical_spent_row_sha256": row_hash,
    }
    receipt_bytes = encoded(receipt)
    members = []
    for person in ("abraham", "isaac", "sarah", "rebekah", "esau", "jacob"):
        if person == "isaac":
            members.append({**{k: receipt[k] for k in ("person_id", "name", "reference", "original", "profile")},
                            "reported_prompt": row["prompt"], "owner_recovery": pin(RECEIPT, receipt_bytes)})
        else:
            members.append(verified_member(queue, person, entries, assignments))
    key = family_key(queue, members, png)
    key_path = KEY / "full-resolution.jpg"
    receipt_key = {"kind": "exact-original-family-comparison", "members": members, "comparison": pin(key_path, key)}
    return {ORIGINAL: png, OWNER: owner, RECEIPT: receipt_bytes,
            key_path: key, KEY / "receipt.json": encoded(receipt_key)}


def apply(queue, files, verify=False):
    missing = []
    for relative, data in files.items():
        target = queue.file(relative)
        if target.exists():
            q.require(target.read_bytes() == data, f"Different existing file: {relative}")
        else:
            q.require(not verify, f"Missing recovery file: {relative}")
            missing.append((target, data))
    # Each staged file is installed without overwrite. A partial local staging
    # can be safely resumed before atomic publication of the entire Git tree.
    for target, data in missing:
        target.parent.mkdir(parents=True, exist_ok=True)
        with tempfile.NamedTemporaryFile(dir=target.parent) as temp:
            temp.write(data)
            temp.flush()
            os.link(temp.name, target)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--original", type=Path)
    parser.add_argument("--owner-record", type=Path)
    args = parser.parse_args()
    if bool(args.original) != bool(args.owner_record):
        parser.error("Supply both source files when importing")
    queue = PortraitQueue(Path(__file__).resolve().parents[1])
    files = recovery_files(queue, (args.original or queue.file(ORIGINAL)).read_bytes(),
                           (args.owner_record or queue.file(OWNER)).read_bytes())
    apply(queue, files, verify=args.original is None)
    print(f"Verified {len(files)} recovery files.")
