"""Rebuild the two owner-review keys from the pinned full original portraits."""
import hashlib
import json
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]


def build(batch):
    portraits = batch["members"]
    width, height = 330, 430
    columns = batch["columns"]
    rows = (len(portraits) + columns - 1) // columns
    sheet = Image.new("RGB", (columns * width, rows * height), "#faf6ed")
    draw = ImageDraw.Draw(sheet)
    for i, member in enumerate(portraits):
        source = ROOT / member["path"]
        if hashlib.sha256(source.read_bytes()).hexdigest() != member["sha256"]:
            raise ValueError(f"Original fingerprint changed: {source}")
        with Image.open(source) as img:
            tile = img.convert("RGB")
        tile.thumbnail((width - 12, height - 68), Image.Resampling.LANCZOS)
        left = (i % columns) * width
        top = (i // columns) * height
        sheet.paste(tile, (left + (width - tile.width) // 2, top + (height - 62 - tile.height) // 2))
        for offset, label, size in [(0, member["name"], 22), (26, member["reference"].replace("–", "-"), 16)]:
            draw.text((left + width // 2, top + height - 58 + offset), label,
                      font=ImageFont.load_default(size=size), fill="#24201a", anchor="mt")
    sheet.save(HERE / batch["key"], optimize=False, compress_level=6)


if __name__ == "__main__":
    for batch in json.loads((HERE / "reconciliation.json").read_text())["batches"]:
        build(batch)
