"""Build labeled full-resolution review keys from a published finite packet."""
import argparse
import json
import re
import subprocess
import tempfile
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont
from new_book_portraits import BASE, SCOPE, digest, encoded, require, roster
from portrait_key import render


def pin(path):
    data = path.read_bytes()
    return {"path": str(path), "bytes": len(data), "sha256": digest(data)}


def member(row, base=BASE):
    person = row["person_id"]
    receipt = base / "receipts" / (person + ".json")
    charge = base / "charges" / (person + ".json")
    record = json.loads(receipt.read_bytes())
    charged = json.loads(charge.read_bytes())
    require(all(charged[k] == v for k, v in row.items()), "Changed charge inputs")
    require(record["person_id"] == person and record["profile_version"] == 1
            and record["charge_sha256"] == pin(charge)["sha256"]
            and record["dispatch_id"] == charged["dispatch_id"], "Receipt differs from charge")
    original = Path(record["original"]["path"])
    require(original.parent == base / "originals" and original.stem == person
            and pin(original) == record["original"], "Original differs from receipt")
    return dict(person_id=person, name=row["name"], reference=row["reference"],
                original=record["original"], receipt=pin(receipt), charge=pin(charge))


def labeled(stage, item):
    with Image.open(item["original"]["path"]) as source:
        w, h = source.size
        key = Image.new("RGB", (w, h + 108), "#faf6ed")
        key.paste(source.convert("RGB"))
    draw = ImageDraw.Draw(key)
    for label, y, size in [(item["name"], h + 10, 38), (item["reference"], h + 60, 26)]:
        while size > 1:
            font = ImageFont.load_default(size=size)
            if draw.textlength(label, font=font) <= w - 8:
                break
            size -= 1
        draw.text((w // 2, y), label, fill="#24201a", font=font, anchor="mt")
    filename = item["person_id"] + "-key.png"
    key.save(stage / filename)
    item.update(key=filename, key_sha256=pin(stage / filename)["sha256"],
                original_dimensions=[w, h], key_dimensions=list(key.size))
    return key


def build(batch, people, source, scope=SCOPE):
    require(re.fullmatch("[a-z0-9-]+", batch) and re.fullmatch("[a-f0-9]{40}", source),
            "Invalid batch or source commit")
    if scope == SCOPE:
        rows = roster()
        ordered = list(rows)
        require(1 <= len(people) <= 5 and len(set(people)) == len(people)
                and len({ordered.index(p) // 5 for p in people}) == 1, "Use one authorized group")
        base = BASE
        items = [member(rows[p], base) for p in people]
    else:
        from numbers_packet import RECOVERY_SCOPE, roster as numbers_roster, selected_base, validate_recovery_hold
        rows = numbers_roster(scope)
        require(len(people) == 8 and people == list(rows) and batch == scope,
                "Use the full eight-person packet in authorized order under its unique scope")
        base = Path("production/portraits") / scope
        if scope == RECOVERY_SCOPE:
            validate_recovery_hold(base, rows.keys(), {p.stem for p in (base / "receipts").glob("*.json")})
        items = [member(rows[p], selected_base(base, p)) for p in people]
        require(len({item["original"]["sha256"] for item in items}) == 8, "Duplicate packet original")
    if scope != SCOPE:
        # Match all three inputs per person to the exact Git snapshot named on the sheet.
        for item in items:
            for field in ("charge", "receipt", "original"):
                path = item[field]["path"]
                expected = subprocess.check_output(["git", "rev-parse", "--verify", f"{source}:{path}"])
                actual = subprocess.check_output(["git", "hash-object", "--", path])
                require(expected == actual, f"{path} differs from published snapshot")
    target = Path("production/portraits/keys") / batch
    require(not target.exists(), "Existing key packet")
    target.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=target.parent) as temp:
        stage = Path(temp) / "packet"
        stage.mkdir()
        keys = [labeled(stage, item) for item in items]
        w, h = max(k.width for k in keys), max(k.height for k in keys)
        cols = min(3, len(keys))
        sheet = Image.new("RGB", (cols * w, ((len(keys)+cols-1)//cols) * h), "#faf6ed")
        for i, key in enumerate(keys):
            sheet.paste(key, ((i % cols)*w + (w-key.width)//2, (i//cols)*h))
        sheet.save(stage / "comparison.jpg", quality=95, subsampling=0, optimize=True)
        render(Path.cwd(), items, stage / "preview.png")
        index = dict(scope=scope, source_commit=source, members=items)
        for field in ("comparison", "preview"):
            filename = "comparison.jpg" if field == "comparison" else "preview.png"
            index[field] = dict(pin(stage / filename), path=filename)
        (stage / "receipt.json").write_bytes(encoded(index))
        stage.rename(target)
    return target


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--scope", default=SCOPE)
    parser.add_argument("--batch", required=True)
    parser.add_argument("--source", required=True, help="Verified published snapshot of all selected receipts")
    parser.add_argument("people", nargs="+")
    args = parser.parse_args()
    print(build(args.batch, args.people, args.source, args.scope))
