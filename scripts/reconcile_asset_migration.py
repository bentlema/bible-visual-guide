"""Reconcile supplied migration report metadata with the pinned asset catalog.
Does not contact S3 or claim a fresh readback. Emits nonsecret version manifest shards.
"""
import argparse
import collections
import hashlib
import json
import re
from pathlib import Path

SOURCE = "351d64478f35c287cb4ab43b6a97183c6f032aef"
CATALOG_BLOB = "2171a79b8e7bd86bf0d2d907f2b2ec3751f9a3d8"
BUCKET = "bible-visual-guide-assets-123082034440-us-west-2-an"
FIELDS = ("path", "git_blob", "bytes", "sha256", "key", "status", "catalog_commit")


def need(ok, message):
    if not ok:
        raise ValueError(message)


def digest(data):
    return hashlib.sha256(data).hexdigest()


def unique_pairs(pairs):
    out = {}
    for k, v in pairs:
        need(k not in out, "Duplicate JSON key")
        out[k] = v
    return out


def parse(data):
    return json.loads(data, object_pairs_hook=unique_pairs)


def reconcile(inv, receipts, isaac, catalog):
    images, assets = inv["images"], catalog["assets"]
    need(inv["commit"] == catalog["inventory_commit"] == SOURCE, "Source mismatch")
    need(len(images) == len(assets) == 1067, "Path count")
    by_path = {x["path"]: x for x in images}
    need(len(by_path) == len(images) and set(by_path) == set(assets), "Path mismatch")
    groups = collections.defaultdict(list)
    for x in images:
        a = assets[x["path"]]
        need(x["status"] == "mapped" and x["key"] == a["key"]
             and x["sha256"] == a["sha256"], "Catalog mismatch: " + x["path"])
        need(re.fullmatch("[a-f0-9]{40}", x["git_blob"])
             and re.fullmatch("[a-f0-9]{64}", x["sha256"])
             and type(x["bytes"]) is int and x["bytes"] > 0, "Invalid metadata")
        need(x["catalog_commit"] == "4a83ae896cc3722e310f4d7734a6549a0f9b91e9",
             "Unexpected supplied catalog commit")
        need(x["key"].split("/")[0] in catalog["categories"], "Unknown category")
        if a.get("alias_of"):
            y = by_path[a["alias_of"]]
            need(all(x[k] == y[k] for k in ("key", "sha256", "bytes", "git_blob")),
                 "Alias mismatch")
        groups[x["key"]].append(x)
    need(len(groups) == len(receipts) == 1056, "Object count")
    need(len({x["sha256"] for x in receipts}) == 1056, "Unique hashes")
    need(len({x["key"] for x in receipts}) == 1056, "Duplicate receipt keys")
    need(set(groups) == {x["key"] for x in receipts}, "Missing receipt key")
    need(isaac in receipts, "Isaac receipt differs")
    total = 0
    manifest = collections.defaultdict(list)
    for r in receipts:
        x = by_path[r["path"]]
        need(all(r[k] == x[k] for k in FIELDS), "Receipt/inventory mismatch: " + r["path"])
        need(r["commit"] == SOURCE and r["bucket"] == BUCKET, "Receipt source/bucket")
        # Version IDs are opaque; a leading dot or underscore is valid.
        need(isinstance(r["version_id"], str) and r["version_id"] != "null"
             and re.fullmatch(r"[A-Za-z0-9._~+/=-]{1,1024}", r["version_id"]),
             "Invalid version")
        need(len(r["paths"]) == len(set(r["paths"]))
             and set(r["paths"]) == {x["path"] for x in groups[r["key"]]}, "Alias set")
        need(all(g["sha256"] == r["sha256"] and g["bytes"] == r["bytes"]
                 for g in groups[r["key"]]), "Alias bytes")
        need(r["media_type"] in ("image/png", "image/jpeg", "image/svg+xml",
                                "image/webp", "image/gif"), "Unexpected media type")
        total += r["bytes"]
        record = {k: r[k] for k in ("key", "version_id", "sha256", "bytes",
                                     "media_type", "width", "height")}
        record["paths"] = sorted(r["paths"])
        manifest[r["key"].split("/")[0]].append(record)
    need(total == 2468958822, "Byte total")
    return manifest


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for arg in ("inventory", "receipts", "isaac", "catalog", "output"):
        p.add_argument(arg, type=Path)
    a = p.parse_args()
    inventory, receipts, isaac, catalog = (getattr(a, k).read_bytes()
                                          for k in ("inventory", "receipts", "isaac", "catalog"))
    need(hashlib.sha1(f"blob {len(catalog)}\0".encode() + catalog).hexdigest()
         == CATALOG_BLOB, "Unexpected catalog blob")
    manifest = reconcile(parse(inventory), [parse(line) for line in receipts.splitlines()],
                         parse(isaac), parse(catalog))
    a.output.mkdir(exist_ok=False)
    for category, rows in manifest.items():
        ordered = sorted(rows, key=lambda x: x["key"])
        for i in range(0, len(ordered), 100):
            index = i // 100 + 1
            record = {"schema": 1, "source_commit": SOURCE, "catalog_blob": CATALOG_BLOB,
                      "bucket": BUCKET, "objects": ordered[i:i+100]}
            (a.output / f"{category}-{index:03d}.json").write_text(
                json.dumps(record, separators=(",", ":"), ensure_ascii=False) + "\n")
    print("PASS: 1067 paths, 1056 exact version receipts/unique SHA-256s, 11 aliases, 2468958822 unique bytes")
    print("Category object counts:", {k: len(v) for k, v in sorted(manifest.items())})
    print("Format counts:", dict(collections.Counter(r["media_type"] for rows in manifest.values() for r in rows)))
    for label, data in (("inventory", inventory), ("receipts", receipts), ("isaac", isaac)):
        print(label, digest(data))


if __name__ == "__main__":
    main()
