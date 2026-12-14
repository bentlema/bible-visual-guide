"""Build and verify full-resolution review copies from an immutable saved trial head."""
import argparse
import hashlib
import json
from pathlib import Path
import re
import subprocess
import sys
import tempfile

from PIL import Image, ImageDraw, ImageFont, __version__ as pillow_version


REPO = "https://github.com/bentlema/bible-visual-guide"

FONT = Path("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf")


def git(root, *args):
    return subprocess.check_output(["git", "-C", str(root), *args], text=True).strip()


def sha(data):
    return hashlib.sha256(data).hexdigest()


def pin(path, relative):
    data = path.read_bytes()
    return {"path": relative.as_posix(), "bytes": len(data), "sha256": sha(data)}


def save_checked(canvas, output, boxes, profile, base):
    settings = {"compress_level": 6}
    if profile:
        settings["icc_profile"] = profile
    canvas.save(output, **settings)
    with Image.open(output) as saved:
        if saved.size != canvas.size or saved.info.get("icc_profile") != profile:
            raise ValueError("Output changed dimensions or color profile")
        for source, (left, top) in boxes:
            right, bottom = left + source.width, top + source.height
            if saved.crop((left, top, right, bottom)).tobytes() != source.tobytes():
                raise ValueError("Output changed original portrait pixels")
    return {"width": canvas.width, "height": canvas.height, "mode": canvas.mode,
            **pin(output, base / output.name)}


def build(root, head, destination, people):
    if not 1 <= len(people) <= 10 or len(set(people)) != len(people):
        raise ValueError("Expected one to ten distinct saved people in panel order")
    if not re.fullmatch("[a-z0-9]+(?:-[a-z0-9]+)*", destination.name):
        raise ValueError("Invalid batch directory name")
    base = Path("production/portraits/keys") / destination.name
    if not re.fullmatch(r"[0-9a-f]{40}", head) or git(root, "rev-parse", "HEAD") != head:
        raise ValueError("Checkout must match exact requested source commit")
    if git(root, "status", "--porcelain", "--untracked-files=all"):
        raise ValueError("Use a clean independent checkout")
    sys.path.insert(0, str(root / "scripts"))
    from portrait_key import verified_member
    from portrait_queue import LEDGER, MANIFEST, REVIEW, PortraitQueue, q

    queue = PortraitQueue(root)
    ledger = q.strict_json(queue.file(LEDGER))
    if ledger["manifest"] != queue.pin(MANIFEST) or ledger["review"] != queue.pin(REVIEW):
        raise ValueError("Ledger and reviewed manifest pins differ")
    manifest = queue.manifest()
    rows = ledger["assignments"]
    sources = {}
    profiles = set()
    for person in people:
        entry = verified_member(queue, person, manifest, rows)
        if entry["execution_kind"] != "two-worker-trial":
            raise ValueError("Unexpected execution kind")
        original = root / entry["original"]["path"]
        if sha(original.read_bytes()) != entry["original"]["sha256"]:
            raise ValueError("Original hash mismatch")
        with Image.open(original) as img:
            profiles.add(img.info.get("icc_profile"))
            source = img.convert("RGBA")
        sources[person] = (entry, source)
    if len({entry["admission"]["sha256"] for entry, _ in sources.values()}) != 1:
        raise ValueError("Portraits belong to different admissions")
    if len(profiles) != 1:
        raise ValueError("Source ICC profiles differ; composite requires explicit color management")
    profile = profiles.pop()
    if not destination.parent.is_dir() or destination.exists():
        raise ValueError("Use a new output directory within an existing parent")
    font_name = ImageFont.truetype(str(FONT), size=54)
    font_ref = ImageFont.truetype(str(FONT), size=32)
    record = {"kind": "two-worker-trial-full-resolution-review-keys",
              "owner_review": "pending", "source_commit": head,
              "source_commit_url": f"{REPO}/commit/{head}",
              "ledger": queue.pin(LEDGER), "manifest": queue.pin(MANIFEST),
              "presentation": {"pillow": pillow_version, "font": FONT.name,
                               "font_sha256": sha(FONT.read_bytes()), "orientation": "native pixel grid",
                               "color_profile_sha256": sha(profile) if profile else None,
                               "mode": "RGBA", "scale": 1, "label_height": 142,
                               "gutter_width": 28}, "people": []}
    paper = (250, 247, 241, 255)
    with tempfile.TemporaryDirectory(dir=destination.parent) as tmp:
        staging = Path(tmp) / "keys"
        staging.mkdir()
        height = max(source.height for _, source in sources.values()) + 142
        width = sum(source.width for _, source in sources.values()) + 28 * (len(people) - 1)
        sheet = Image.new("RGBA", (width, height), paper)
        left = 0
        boxes = []
        for person, (entry, source) in sources.items():
            card = Image.new("RGBA", (source.width, source.height + 142), paper)
            card.paste(source, (0, 0))
            draw = ImageDraw.Draw(card)
            for y, label, font, color in [(43, entry["name"], font_name, "#30291f"),
                                          (99, entry["reference"], font_ref, "#5c5347")]:
                bbox = draw.textbbox((source.width // 2, source.height + y), label, font=font, anchor="mm")
                if bbox[0] < 8 or bbox[2] > source.width - 8 or bbox[1] < source.height or bbox[3] > card.height:
                    raise ValueError("Label falls outside caption area")
                draw.text((source.width // 2, source.height + y), label, font=font, fill=color, anchor="mm")
            key = save_checked(card, staging / (person + "-key.png"), [(source, (0, 0))], profile, base)
            sheet.paste(card, (left, 0))
            boxes.append((source, (left, 0)))
            record["people"].append({**entry,
                "original_url": f"{REPO}/blob/{head}/" + entry["original"]["path"],
                "receipt_url": f"{REPO}/blob/{head}/" + entry["receipt"]["path"],
                "decoded_pixel_sha256_rgba": sha(source.tobytes()), "width": source.width, "height": source.height,
                "individual_key": key, "comparison_original_xy": [left, 0]})
            left += source.width + 28
        record["comparison_key"] = save_checked(sheet, staging / "comparison-key.png", boxes, profile, base)
        (staging / "receipt.json").write_text(json.dumps(record, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
        staging.rename(destination)
    return record


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("checkout", type=Path)
    parser.add_argument("source_commit")
    parser.add_argument("output", type=Path)
    parser.add_argument("people", nargs="+")
    args = parser.parse_args()
    result = build(args.checkout.resolve(strict=True), args.source_commit, args.output.resolve(), args.people)
    print(json.dumps({"comparison": result["comparison_key"], "people": [p["individual_key"] for p in result["people"]]}))
