#!/usr/bin/env python3
"""Compose candidate keys from published issue 18 portraits, preserving their originals.

From a clean checkout of published main:
    python scripts/portrait_key.py --batch early-family-revisions seth enos

The ordered IDs determine panel order. The new immutable directory is under
production/portraits/keys. Publish the entire directory together.
"""
import argparse
import hashlib
import json
import os
from pathlib import Path
import sys
import tempfile

from portrait_queue import BASE, LEDGER, MANIFEST, REPO, REVIEW, SLUG, UUID, PortraitQueue, q


def verified_member(queue, person, manifest, assignments):
    q.require(person in manifest and person in assignments, f"Missing assignment: {person}")
    entry, row = manifest[person], assignments[person]
    if person == "bilhah" and row.get("execution_kind") == "owner-supervised-foreground":
        from bilhah_foreground import ADMISSION, DECISION, RECEIPT, evidence
        decision = evidence(queue, DECISION)
        receipt = q.strict_json(queue.file(RECEIPT))
        original = BASE / "originals" / ("bilhah." + decision["extension"])
        q.require(row["state"] == "saved" and queue.pin(RECEIPT) == row["receipt"]
                  and receipt["kind"] == "owner-supplied-foreground-original" and receipt["person_id"] == person
                  and queue.pin(original) == receipt["original"] == row["original"]
                  and row["original"]["sha256"] == decision["sha256"]
                  and receipt["review"] == queue.pin(DECISION) and receipt["source_commit"] == decision["source_commit"]
                  and receipt["claim"]["admission"] == row["admission"] == queue.pin(ADMISSION)
                  and receipt["claim"]["attempt"] == row["attempt"] == decision["attempt"]
                  and receipt["claim"]["id"] == row["id"] == decision["assignment"]
                  and entry["prompt"] == row["prompt"] == decision["reported_prompt"]
                  and entry["profile"] == row["profile"] == decision["profile"],
                  "Foreground receipt disagrees with reviewed original or claim")
        return {"person_id": person, **{k: entry[k] for k in ("name", "reference", "profile", "prompt")},
                "execution_kind": row["execution_kind"], "original": row["original"], "receipt": row["receipt"]}
    q.require(row["state"] == "saved", f"Portrait is not saved: {person}")
    if row.get("execution_kind") == "jacob-household-trial":
        from jacob_trial import ADMISSION, PEOPLE
        q.require(person in PEOPLE and row["worker"] == "foreground" and row["session"].strip()
                  and row["admission"] == queue.pin(ADMISSION), "Trial identity or admission differs")
        receipt_id = row["attempt"]
        origin = {"execution_kind": row["execution_kind"], "session": row["session"]}
    elif row.get("execution_kind") == "independent-portrait-batch":
        from jacob_trial import BATCH_SCOPE, FirstPortraitBatch, admission_records, review_scope
        path = Path(row["admission"]["path"])
        source, review, source_pin = admission_records(queue, path)
        batch = FirstPortraitBatch(path, tuple(source["people"]), source["max_calls"])
        review_scope(source, review, source_pin, BATCH_SCOPE, row["session"])
        q.require(person in batch.people and source["batch_id"] == path.parent.name
                  and row["worker"] == "foreground" and row["session"] == source["session"]
                  and row["session"].strip() and row["admission"] == queue.pin(path),
                  "Batch identity, session or admission differs")
        receipt_id = row["attempt"]
        origin = {"execution_kind": row["execution_kind"], "session": row["session"]}
    else:
        q.require(UUID.fullmatch(row["run"]), "Invalid scheduler occurrence")
        receipt_id = row["run"]
        origin = {"scheduler_run": row["run"]}
    original = row["original"]
    extension = {"image/jpeg": ".jpg", "image/png": ".png"}[row["image"]["mime_type"]]
    original_path = BASE / "originals" / (person + extension)
    receipt_path = BASE / "receipts" / (person + "-" + receipt_id + ".json")
    q.require(queue.pin(original_path) == original and queue.pin(receipt_path) == row["receipt"],
              f"Original or receipt changed: {person}")
    q.require(q.image_info(queue.file(original_path)) == row["image"], f"Image dimensions or type changed: {person}")
    receipt = q.strict_json(queue.file(receipt_path))
    q.require(receipt["person_id"] == person and all(receipt[k] == v for k, v in row.items() if k != "receipt"),
              f"Receipt disagrees with ledger: {person}")
    q.require(all(entry[k] == row[k] for k in ("profile", "prompt")), f"Input pins disagree: {person}")
    prompt = queue.file(entry["prompt"]["path"]).read_bytes().decode("utf-8")
    q.require(receipt["parameters"] == {"prompt": prompt, "transparent_background": False},
              f"Receipt does not identify exact prompt: {person}")
    return {"person_id": person, "name": entry["name"], "reference": entry["reference"],
            "worker": row["worker"], **origin, "dispatch": row["dispatch"],
            "profile": entry["profile"], "profile_pointer": entry.get("profile_pointer", ""),
            "profile_record_sha256": entry.get("profile_record_sha256"), "prompt": entry["prompt"],
            "original": original, "receipt": row["receipt"]}


def render(root, members, output):
    from PIL import Image, ImageDraw, ImageFont

    # Match the whole-image, uncropped LANCZOS tiles used by the recovery keys.
    cols = min(4, len(members))
    tile_w, tile_h = 330, 430
    sheet = Image.new("RGB", (cols * tile_w, ((len(members) + cols - 1) // cols) * tile_h), "#faf6ed")
    draw = ImageDraw.Draw(sheet)
    for i, member in enumerate(members):
        with Image.open(root / member["original"]["path"]) as source:
            tile = source.convert("RGB")
        tile.thumbnail((318, 362), Image.Resampling.LANCZOS)
        x, y = i % cols * tile_w, i // cols * tile_h
        sheet.paste(tile, (x + (tile_w - tile.width) // 2, y + (368 - tile.height) // 2))
        for label, offset, size in [(member["name"], 372, 22), (member["reference"], 398, 16)]:
            label = label.replace("–", "-").replace("’", "'")
            font = ImageFont.load_default(size=size)
            while draw.textlength(label, font=font) > tile_w - 12 and size > 10:
                size -= 1
                font = ImageFont.load_default(size=size)
            q.require(draw.textlength(label, font=font) <= tile_w - 12, "Portrait label exceeds tile width")
            draw.text((x + tile_w // 2, y + offset), label, font=font, fill="#24201a", anchor="mt")
    sheet.save(output, optimize=False, compress_level=6)


def build(queue, batch, people):
    from PIL import __version__ as pillow_version

    q.require(SLUG.fullmatch(batch) and people and len(people) == len(set(people))
              and all(SLUG.fullmatch(person) for person in people), "Require batch slug and distinct ordered IDs")
    head = queue.publication(queue.root, REPO)
    manifest = queue.manifest()
    ledger = q.strict_json(queue.file(LEDGER))
    q.require(ledger["schema_version"] == 1 and ledger["manifest"] == queue.pin(MANIFEST)
              and ledger["review"] == queue.pin(REVIEW), "Published ledger input pins have changed")
    members = [verified_member(queue, person, manifest, ledger["assignments"]) for person in people]
    target = queue.file(BASE / "keys" / batch)
    q.require(not target.exists(), "This batch already exists; preserve it")
    target.parent.mkdir(parents=True, exist_ok=True)
    receipt = {"schema_version": 1, "batch": batch, "source_commit": head, "ledger": queue.pin(LEDGER),
               "manifest": ledger["manifest"], "review": ledger["review"], "pillow": pillow_version, "pages": []}
    lines = ["# Candidate portrait review", "", f"Source commit `{head}`.", "",
             "Each panel shows the full original. Each likeness awaits Mark’s individual decision.", ""]
    # Stage inside the same filesystem, publishing all pages/index/receipt as one rename.
    with tempfile.TemporaryDirectory(dir=target.parent) as tmp:
        stage = Path(tmp) / "batch"
        stage.mkdir()
        for start in range(0, len(members), 8):
            group = members[start:start + 8]
            number = start // 8 + 1
            filename = f"key-{number:03d}.png"
            page = stage / filename
            render(queue.root, group, page)
            receipt["pages"].append({"file": filename, "sha256": hashlib.sha256(page.read_bytes()).hexdigest(),
                                     "bytes": page.stat().st_size, "members": group})
            lines += [f"## [Comparison key {number}]({filename})", "",
                      "| Person | Scripture | Source files |", "| --- | --- | --- |"]
            for member in group:
                links = []
                for label, key in [("Original", "original"), ("Profile", "profile"), ("Prompt", "prompt"),
                                   ("Worker receipt", "receipt")]:
                    path = os.path.relpath(queue.root / member[key]["path"], target)
                    links.append(f"[{label}]({path})")
                lines.append(f"| {member['name']} | {member['reference']} | {' · '.join(links)} |")
            lines.append("")
        (stage / "README.md").write_text("\n".join(lines), encoding="utf-8")
        (stage / "receipt.json").write_text(json.dumps(receipt, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
        stage.rename(target)
    return target


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--batch", required=True)
    parser.add_argument("people", nargs="+")
    args = parser.parse_args()
    try:
        print(build(PortraitQueue(Path(__file__).resolve().parents[1]), args.batch, args.people))
    except (q.QueueError, ImportError, KeyError, OSError, ValueError) as exc:
        sys.exit(str(exc))
