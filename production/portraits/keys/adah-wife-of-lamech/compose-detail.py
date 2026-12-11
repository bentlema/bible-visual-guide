"""Build the full-resolution household comparison from the pinned PNG originals."""
import hashlib
import json
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

here = Path(__file__).resolve().parent
root = here.parents[3]
members = json.loads((here / "receipt.json").read_text())["pages"][0]["members"]
portraits = []
for member in members:
    pin = member["original"]
    path = root / pin["path"]
    if hashlib.sha256(path.read_bytes()).hexdigest() != pin["sha256"]:
        raise ValueError(f"Original fingerprint differs for {member['name']}")
    with Image.open(path) as image:
        portraits.append(image.convert("RGB"))

width = max(image.width for image in portraits) + 32
height = max(image.height for image in portraits) + 32
sheet = Image.new("RGB", (len(members) * width, height + 116), "#faf6ed")
draw = ImageDraw.Draw(sheet)
for column, (member, portrait) in enumerate(zip(members, portraits)):
    x = column * width
    sheet.paste(portrait, (x + (width - portrait.width) // 2, (height - portrait.height) // 2))
    for label, offset, size in [(member["name"], 4, 46), (member["reference"], 64, 30)]:
        draw.text((x + width // 2, height + offset), label, anchor="mt",
                  fill="#24201a", font=ImageFont.load_default(size=size))
sheet.save(here / "full-resolution.jpg", quality=94, subsampling=0)
