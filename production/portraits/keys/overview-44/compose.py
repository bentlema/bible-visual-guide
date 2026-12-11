"""Rebuild the 44-person key with the historical panel order and source fingerprints."""
import hashlib
import io
import json
import sys
from pathlib import Path

from PIL import Image

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
sys.path.insert(0, str(ROOT / "scripts"))
from portrait_key import render


def read(path):
    return json.loads(path.read_text())


def encode(sheet):
    result = io.BytesIO()
    sheet.save(result, format="JPEG", quality=93, subsampling=0)
    return result.getvalue()


def main():
    prior = HERE.parent / "overview-42"
    members = read(prior / "members.json")
    batch = read(HERE.parent / "methusael-lamech/receipt.json")
    members.extend(batch["pages"][0]["members"])
    if len(members) != 44 or len({m["person_id"] for m in members}) != 44:
        raise ValueError("Expected 44 distinct source portraits")
    history = ROOT / "art-direction/reference-recovery"
    historical_tiles = {}
    for batch in read(history / "reconciliation.json")["batches"]:
        with Image.open(history / batch["key"]) as key:
            for i, member in enumerate(batch["members"]):
                x, y = i % batch["columns"] * 330, i // batch["columns"] * 430
                historical_tiles[member["character_id"]] = key.crop((x, y, x + 330, y + 430))
    sheet = Image.new("RGB", (1980, 3440), "#faf6ed")
    for i, member in enumerate(members):
        pin = member["original"]
        data = (ROOT / pin["path"]).read_bytes()
        if len(data) != pin["bytes"] or hashlib.sha256(data).hexdigest() != pin["sha256"]:
            raise ValueError(f"Changed original for {member['name']}")
        tile = historical_tiles.get(member["person_id"])
        if tile is None:
            buffer = io.BytesIO()
            # The shared renderer selects PNG format from the output name.
            buffer.name = "tile.png"
            render(ROOT, [member], buffer)
            tile = Image.open(buffer)
        sheet.paste(tile, (i % 6 * 330, i // 6 * 430))
        if i == 41 and encode(sheet.crop((0, 0, 1980, 3010))) != (prior / "key.jpg").read_bytes():
            raise ValueError("Prior 42-person master did not reproduce")
    (HERE / "key.jpg").write_bytes(encode(sheet))
    (HERE / "members.json").write_text(json.dumps(members, indent=2, ensure_ascii=False) + "\n")


if __name__ == "__main__":
    main()
