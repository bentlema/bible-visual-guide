"""Check a recovered comparison against its exact originals in private scratch."""
import argparse
from io import BytesIO
from pathlib import Path
import tempfile

from PIL import Image
from new_book_portrait_keys import labeled
from portrait_key import render
import private_packet_gallery as gallery
import production_batch as batch
import recover_s3_version as recovery
from s3_numbers_packet import digest, outside_repo, pinned, qualification, require
from s3_numbers_keys import local_member


def verify_pixels(items, directory):
    """Reconstruct in memory with the same Pillow build. No AWS calls or Git writes."""
    require(len(items) == 8, "Expected eight members")
    with tempfile.TemporaryDirectory(dir=directory.parent) as temp:
        root = Path(temp)
        keys = []
        for row in items:
            copy = dict(row)
            key = labeled(root, copy)
            require((root/copy["key"]).read_bytes() == (directory/copy["key"]).read_bytes(),
                    "Original or label differs in " + copy["key"])
            keys.append(key)
        w = max(im.width for im in keys)
        h = max(im.height for im in keys)
        proof = Image.new("RGB", (3*w,3*h), "#faf6ed")
        for i, key in enumerate(keys):
            y, x = divmod(i, 3)
            proof.paste(key, (x*w+(w-key.width)//2, y*h))
        expected = BytesIO()
        proof.save(expected,format="JPEG",quality=95,subsampling=0,optimize=True)
        require((directory/"comparison.jpg").read_bytes() == expected.getvalue(),
                "Comparison differs from the eight ordered keys")
        render(root, items, root/"preview.png")
        require((directory/"preview.png").read_bytes() == (root/"preview.png").read_bytes(),
                "Preview differs from ordered originals and labels")


def verify(commit, originals, directory):
    originals, directory = outside_repo(originals), outside_repo(directory)
    receipt = batch.KEYS+"/receipt.json"
    doc = recovery.pinned(commit,receipt)
    batch.release(lambda path: pinned(Path(path),commit))
    requested = gallery.plan(receipt, doc)
    plan = pinned(Path(batch.KEYS)/"asset-plan.json",commit)
    require(doc["asset_plan_sha256"] == digest(plan), "Changed plan")
    rows = qualification(batch.SCOPE)
    items = []
    for row in rows.values():
        member, item = local_member(batch.SCOPE,Path(batch.BASE),row,originals,doc["source_commit"])
        require(member == doc["members"][len(items)], "Member changed since publication")
        items.append(item)
    for name,key in requested.items():
        entry = recovery.select(receipt,doc,key)
        data = (directory/name).read_bytes()
        require(len(data) == entry["bytes"] and digest(data) == entry["sha256"], "Changed " + name)
        with Image.open(BytesIO(data)) as image:
            require(image.format == ("JPEG" if name == "comparison.jpg" else "PNG"), "Wrong image type")
            image.load()
    verify_pixels(items, directory)
    print("PASS 8 original and label matches, full comparison, preview and 10 file digests")
    print("No likeness approval inferred.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--commit",required=True)
    parser.add_argument("--members",type=Path,required=True)
    parser.add_argument("--gallery",type=Path,required=True)
    args = parser.parse_args()
    verify(args.commit,args.members,args.gallery)
