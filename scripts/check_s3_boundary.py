"""Read-only Sihon–Agag inventory for the last Git packet, before final migration.

From a complete clone run `git fetch origin main`, then `python3 scripts/check_s3_boundary.py`.
Only committed Git objects are examined. Exit 2 means incomplete, 1 means inconsistent
or unavailable, 0 means ready for migration review. JSON on stdout never authorizes
upload or cutover. It contains the 18 proposed mappings only on success. No AWS calls.
"""
import hashlib
import json
import os
from pathlib import PurePosixPath
import re
import subprocess
import sys

BASE = "a94674349e2c637067586ab6f42165094659a415"
RECONCILED = "ce37c6118cd495cb5cfc6e70841a7466ffdadb1b"
COMPLETED = "88b2a4b2c078ff0ee5d79a76498c88d91a9ae7e1"
SCOPE = "20261220-numbers-sihon-agag"
PACKET = f"production/portraits/{SCOPE}"
KEYS = f"production/portraits/keys/{SCOPE}"
AUTH = f"docs/portrait-authorizations/{SCOPE}"
REGISTRY = "art-direction/character-registry/numbers-v1.json"
CATALOG = "docs/asset-layout.json"
MANIFEST = "publication/migration/"
MEDIA = set("""
.png .jpg .jpeg .jfif .gif .webp .avif .heic .heif .tif .tiff .bmp .ico .svg .svgz
.eps .psd .xcf .raw .dng .pdf .mp4 .mov .mkv .webm .avi .m4v .mpeg .mpg .mp3 .wav
.flac .ogg .opus .aac .m4a .zip .7z .tar .gz
""".split())


def require(condition, message):
    if not condition:
        raise ValueError(message)


def git(*args):
    return subprocess.check_output(["git", "--no-replace-objects", *args],
                                   env=dict(os.environ, GIT_NO_LAZY_FETCH="1"),
                                   stderr=subprocess.DEVNULL)


def tree(ref):
    result = {}
    for raw in git("ls-tree", "--full-tree", "-rz", ref).split(b"\0"):
        if raw:
            meta, path = raw.split(b"\t", 1)
            mode, _, oid = meta.decode().split()
            result[path.decode()] = (mode, oid)
    return result


def sha(data):
    return hashlib.sha256(data).hexdigest()


def baseline(head, trusted, read):
    shards = {p for p in trusted if p.startswith(MANIFEST)}
    require(len(shards) == 15 and shards == {p for p in head if p.startswith(MANIFEST)},
            "Unexpected migration shard set")
    for path in shards | {CATALOG, REGISTRY, AUTH+".json", AUTH+"-inputs.json", PACKET+"/review.json"}:
        require(head.get(path) == trusted[path], "Reconciled metadata changed: "+path)
    catalog = json.loads(read(CATALOG))
    entries = catalog["assets"]
    paths, keys, hashes, total = set(), set(), set(), 0
    for path in shards:
        shard = json.loads(read(path))
        require(shard["source_commit"][:8] == path.split("/")[2], "Incorrect manifest source")
        for obj in shard["objects"]:
            keys.add(obj["key"])
            hashes.add(obj["sha256"])
            total += obj["bytes"]
            require(obj["version_id"] and obj["version_id"] != "null", "Missing version")
            for p in obj["paths"]:
                require(p not in paths and all(entries[p][k] == obj[k] for k in ("key", "sha256")),
                        "Baseline catalog conflict")
                paths.add(p)
    require(catalog["inventory_commit"] == BASE and set(entries) == paths and len(paths) == 1229
            and len(keys) == len(hashes) == 1218 and total == 3035479881, "Unexpected baseline")
    return paths, keys, hashes


def roster(read, head):
    ids = json.loads(read(AUTH+".json"))["batch"][0]["ids"]
    rows = json.loads(read(AUTH+"-inputs.json"))["groups"][0]
    profiles = json.loads(read(REGISTRY))["people"]
    review = json.loads(read(PACKET+"/review.json"))
    require(review["decision"] == "approved" and review["scope"] == SCOPE
            and review["authorization_blob"] == head[AUTH+".json"][1]
            and review["inputs_blob"] == head[AUTH+"-inputs.json"][1]
            and len(set(ids)) == len(ids) == 8 and [x["person_id"] for x in rows] == ids,
            "Roster differs from reviewed authorization")
    for row in rows:
        person = row["person_id"]
        profile = profiles[person]["profile"]
        # All eight profiles in the pinned registry explicitly use this reference stage.
        require(row["registry"] == REGISTRY and row["registry_blob"] == head[REGISTRY][1]
                and row["profile_pointer"] == f"/people/{person}/profile" and profile["version"] == 1
                and profile["appearance"]["apparent_stage_and_build"].startswith("Adult reference stage;"),
                "Review the stage before proposing a key")
    return rows


def check_changes(old, head, trusted, paths, allowed, read):
    for p in paths:
        require(head.get(p) == old[p], "Historical image changed or missing")
    for p in trusted:
        if p.startswith(PACKET+"/"):
            require(head.get(p) == trusted[p], "Existing packet evidence changed")
    for p in old.keys() | head.keys():
        if old.get(p) == head.get(p):
            continue
        if p in allowed:
            require(p not in old and head[p][0] == "100644", "Expected a new regular file")
            continue
        require(PurePosixPath(p).suffix.lower() not in MEDIA, "Unexpected media delta")
        if p in head:
            data = read(p)
            require(b"\0" not in data and not data.startswith(b"version https://git-lfs.github.com/spec/")
                    and not re.search(rb"data:(?:image|audio|video)/[^,;\s]+[;,]", data, re.I),
                    "Unexpected binary, pointer or inline media")
            data.decode("utf-8")


def packet_snapshot(trusted, completed, head):
    # The last two painter assignments renewed the roster and its review together.
    pins = trusted.copy()
    for path, entry in completed.items():
        if path.startswith((PACKET+"/", KEYS+"/")):
            require(head.get(path) == entry, "Completed packet changed: "+path)
            pins[path] = entry
    return pins


def inspect(commit):
    git("merge-base", "--is-ancestor", BASE, RECONCILED)
    git("merge-base", "--is-ancestor", RECONCILED, commit)
    old, trusted, head = tree(BASE), tree(RECONCILED), tree(commit)

    git("merge-base", "--is-ancestor", RECONCILED, COMPLETED)
    git("merge-base", "--is-ancestor", COMPLETED, commit)
    trusted = packet_snapshot(trusted, tree(COMPLETED), head)

    def read(path):
        require(head[path][0] in ("100644", "100755"), "Nonregular file")
        return git("cat-file", "blob", head[path][1])

    paths, keys, hashes = baseline(head, trusted, read)
    rows = roster(read, head)
    ids = [r["person_id"] for r in rows]
    originals = {p: f"{PACKET}/originals/{p}.png" for p in ids}
    review = [p+"-key.png" for p in ids] + ["comparison.jpg", "preview.png"]
    allowed = set(originals.values()) | {KEYS+"/"+name for name in review}
    check_changes(old, head, trusted, paths, allowed, read)
    for folder in ("charges", "receipts"):
        require({p for p in head if p.startswith(f"{PACKET}/{folder}/")} <=
                {f"{PACKET}/{folder}/{p}.json" for p in ids}, "Unexpected packet identity")
    inventory, members, uncharged, unresolved = [], [], [], []

    def pin(path, label=None, key=None):
        data = read(path)
        digest = sha(data)
        if key:
            signature = b"\xff\xd8\xff" if path.endswith(".jpg") else b"\x89PNG\r\n\x1a\n"
            require(data.startswith(signature) and key not in keys and digest not in hashes,
                    "Wrong media signature or duplicate object")
            keys.add(key)
            hashes.add(digest)
            inventory.append(dict(path=path, git_blob=head[path][1], key=key, bytes=len(data),
                                  sha256=digest, status="mapped"))
        return dict(path=label or path, bytes=len(data), sha256=digest)

    for row in rows:
        p = row["person_id"]
        cp, rp = f"{PACKET}/charges/{p}.json", f"{PACKET}/receipts/{p}.json"
        if cp not in head:
            require(rp not in head and originals[p] not in head, "Original without a charge")
            uncharged.append(p)
            continue
        charge = json.loads(read(cp))
        require(all(charge[k] == v for k,v in row.items()) and charge["scope"] == SCOPE
                and charge["dispatch_id"] == f"{SCOPE}-{p}-v1"
                and charge["prompt_sha256"] == sha(row["prompt"].encode()), "Invalid charge")
        if rp not in head:
            unresolved.append(p)
            continue
        receipt = json.loads(read(rp))
        member = dict(person_id=p, name=row["name"], reference=row["reference"],
                      charge=pin(cp), receipt=pin(rp),
                      original=pin(originals[p], key=f"people/individuals/{p}/adult/v001/original.png"))
        require(receipt["person_id"] == p and receipt["profile_version"] == 1
                and receipt["dispatch_id"] == charge["dispatch_id"]
                and receipt["charge_sha256"] == member["charge"]["sha256"]
                and receipt["original"] == member["original"], "Invalid original receipt")
        members.append(member)

    index = KEYS+"/receipt.json"
    missing = [name for name in review+["receipt.json"] if KEYS+"/"+name not in head]
    if missing or len(members) < 8:
        return dict(status="pending", commit=commit, verified_originals=len(members),
                    uncharged=uncharged, unresolved=unresolved, missing_review=missing)

    packet = json.loads(read(index))
    source = packet["source_commit"]
    require(packet["scope"] == SCOPE and len(packet["members"]) == 8
            and re.fullmatch("[0-9a-f]{40}", source), "Invalid comparison receipt")
    git("merge-base", "--is-ancestor", source, commit)
    snapshot = tree(source)

    def key_pin(name):
        asset, ext = name.rsplit(".", 1)
        return pin(KEYS+"/"+name, name,
                   f"people/comparison-keys/numbers/{SCOPE}/{asset}/v001/original.{ext}")

    for actual, expected in zip(packet["members"], members):
        for field in ("charge", "receipt", "original"):
            path = expected[field]["path"]
            require(snapshot[path] == head[path], "Review snapshot changed")
        name = expected["person_id"]+"-key.png"
        require(all(actual[k] == v for k,v in expected.items()) and actual["key"] == name
                and actual["key_sha256"] == key_pin(name)["sha256"], "Review member mismatch")
    for field, name in (("comparison", "comparison.jpg"), ("preview", "preview.png")):
        require(packet[field] == key_pin(name), "Review file mismatch")
    require(len(inventory) == 18, "Incorrect packet size")
    return dict(status="ready_for_migration_review", commit=commit, baseline=BASE,
                images=inventory, bytes=sum(row["bytes"] for row in inventory))


def main():
    try:
        require(len(sys.argv) == 1, "Use the fetched origin/main checkout")
        commit = git("rev-parse", "--verify", "refs/remotes/origin/main^{commit}").decode().strip()
        report = inspect(commit)
        print(json.dumps(report, indent=2))
        return 0 if report["status"] == "ready_for_migration_review" else 2
    except (ValueError, KeyError, TypeError, IndexError, AttributeError, OSError,
            subprocess.CalledProcessError) as error:
        print("Boundary check stopped.", str(error) if type(error) is ValueError else type(error).__name__,
              file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
