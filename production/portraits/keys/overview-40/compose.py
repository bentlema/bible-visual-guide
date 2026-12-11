"""Rebuild the 40-person key with the historical panel order and source fingerprints."""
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
    prior = HERE.parent / "overview-38"
    members = read(prior / "members.json")
    isaac = read(ROOT / "production/portraits/recoveries/isaac.json")
    irad = read(HERE.parent / "irad/receipt.json")["pages"][0]["members"][0]
    members.extend([isaac, irad])
    if len({m["person_id"] for m in members}) != 40:
        raise ValueError("Expected 40 distinct source portraits")
    history = ROOT / "art-direction/reference-recovery"
    historical_tiles = {}
    for batch in read(history / "reconciliation.json")["batches"]:
        with Image.open(history / batch["key"]) as key:
            for i, member in enumerate(batch["members"]):
                x, y = i % batch["columns"] * 330, i // batch["columns"] * 430
                historical_tiles[member["character_id"]] = key.crop((x, y, x + 330, y + 430))
    sheet = Image.new("RGB", (1980, 3010), "#faf6ed")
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
        if i == 37 and encode(sheet) != (prior / "key.jpg").read_bytes():
            raise ValueError("Prior 38-person master did not reproduce")
    (HERE / "key.jpg").write_bytes(encode(sheet))
    (HERE / "members.json").write_text(json.dumps(members, indent=2, ensure_ascii=False) + "\n")


if __name__ == "__main__":
    main()
