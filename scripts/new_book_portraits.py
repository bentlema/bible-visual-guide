"""Prepare finite portrait transactions in a checkout. Coordinator publishes by expected HEAD."""
import argparse
import hashlib
import json
import re
import subprocess
from datetime import datetime, timezone
from pathlib import Path

SCOPE = "20261215-leviticus-numbers-first-15"
AUTH = Path("docs/portrait-authorizations")
BASE = Path("production/portraits") / SCOPE
ADAPTER = Path("scripts/new_book_portraits.py")


def require(ok, message):
    if not ok:
        raise ValueError(message)


def digest(data):
    return hashlib.sha256(data).hexdigest()


def blob(data):
    return hashlib.sha1(f"blob {len(data)}\0".encode() + data).hexdigest()


def pinned(path, expected):
    data = path.read_bytes()
    require(blob(data) == expected, f"Changed pinned file: {path}")
    return json.loads(data)


def create(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("xb") as stream:
        stream.write(data)


def encoded(obj):
    return (json.dumps(obj, indent=2, ensure_ascii=False) + "\n").encode()


def roster():
    auth = pinned(AUTH / (SCOPE + ".json"), "a5a526663277c4d989307a01c5a994062d6871b1")
    packet = pinned(AUTH / "20261215-leviticus-numbers-inputs.json", "a6378968ed1b640670a3bb7678355e56d5ed1f72")
    rows = [row for group in packet["groups"] for row in group]
    require([r["person_id"] for r in rows] == [p for b in auth["batch"] for p in b["ids"]], "Scope mismatch")
    for row in rows:
        person = pinned(Path(row["registry"]), row["registry_blob"])["people"][row["person_id"]]
        require(person["profile"]["version"] == 1 and person["name"] == row["name"], "Profile mismatch")
    return {r["person_id"]: r for r in rows}


def load_review():
    review = json.loads((BASE / "review.json").read_bytes())
    require(review["decision"] == "approved" and review["scope"] == SCOPE and review["reviewer"]
            and review["adapter_sha256"] == digest(ADAPTER.read_bytes())
            and review["inputs_blob"] == "a6378968ed1b640670a3bb7678355e56d5ed1f72", "Independent review missing or stale")


def charge(row):
    load_review()
    person = row["person_id"]
    legacy = json.loads(Path("production/portraits/ledger.json").read_bytes())["assignments"]
    require(person not in legacy and all(r.get("person_id") != person for r in legacy.values()), "Existing legacy assignment")
    for hold in Path("production/portraits/keys").glob("*/owner-hold.json"):
        require(all(d["person_id"] != person for d in json.loads(hold.read_bytes())["decisions"]), "Owner hold")
    require(not (BASE / "receipts" / (person + ".json")).exists()
            and not any((BASE / "originals").glob(person + ".*")), "Existing output")
    path = BASE / "charges" / (person + ".json")
    record = dict(row, scope=SCOPE, dispatch_id=f"{SCOPE}-{person}-v1",
                  prompt_sha256=digest(row["prompt"].encode()), charged_at=datetime.now(timezone.utc).isoformat())
    create(path, encoded(record))
    print(path)


def save(row, source, commit):
    person = row["person_id"]
    path = BASE / "charges" / (person + ".json")
    require(re.fullmatch("[0-9a-f]{40}", commit), "Invalid charge commit")
    subprocess.run(["git", "merge-base", "--is-ancestor", commit, "HEAD"], check=True)
    addition = subprocess.check_output(["git", "diff-tree", "--no-commit-id", "-r", "--diff-filter=A", "--name-only", commit, "--", str(path)], text=True)
    require(addition.splitlines() == [str(path)], "Commit did not introduce this charge")
    require(subprocess.check_output(["git", "show", f"{commit}:{path}"]) == path.read_bytes(), "Charge differs")
    charge_record = json.loads(path.read_bytes())
    require(all(charge_record[k] == v for k, v in row.items()), "Charge input mismatch")
    data = Path(source).read_bytes()
    from PIL import Image
    from io import BytesIO
    with Image.open(BytesIO(data)) as image:
        ext = {"PNG": "png", "JPEG": "jpg", "WEBP": "webp"}[image.format]
        image.load()
    original = BASE / "originals" / f"{person}.{ext}"
    receipt = BASE / "receipts" / (person + ".json")
    require(not receipt.exists(), "Receipt exists")
    require(all(p == original for p in original.parent.glob(person + ".*")), "Conflicting original extension")
    for existing in (BASE / "originals").glob("*"):
        if digest(existing.read_bytes()) == digest(data) and existing != original:
            raise ValueError("Original already used")
    if original.exists():
        require(original.read_bytes() == data, "Conflicting recovery original")
    else:
        create(original, data)
    record = dict(person_id=person, profile_version=1, dispatch_id=charge_record["dispatch_id"],
                  origin_url=f"https://github.com/bentlema/bible-visual-guide/commit/{commit}",
                  charge_sha256=digest(path.read_bytes()), original=dict(path=str(original), bytes=len(data), sha256=digest(data)),
                  saved_at=datetime.now(timezone.utc).isoformat(), owner_review="pending")
    create(receipt, encoded(record))
    print(receipt)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="action", required=True)
    commands.add_parser("status")
    commands.add_parser("charge").add_argument("person")
    saver = commands.add_parser("save")
    for field in ("person", "source", "commit"):
        saver.add_argument(field)
    args = parser.parse_args()
    rows = roster()
    if args.action == "status":
        for person in rows:
            name = person + ".json"
            charge_path = BASE / "charges" / name
            receipt = BASE / "receipts" / name
            state = "charged" if charge_path.exists() else "eligible"
            if receipt.exists():
                row = json.loads(receipt.read_bytes())
                pin = row["original"]
                original = Path(pin["path"])
                require(original.parent == BASE / "originals" and original.stem == person
                        and row["person_id"] == person and row["charge_sha256"] == digest(charge_path.read_bytes())
                        and original.stat().st_size == pin["bytes"] and digest(original.read_bytes()) == pin["sha256"], "Invalid receipt")
                state = "saved"
            print(person, state)
    elif args.action == "charge":
        charge(rows[args.person])
    else:
        save(rows[args.person], args.source, args.commit)


if __name__ == "__main__":
    main()
