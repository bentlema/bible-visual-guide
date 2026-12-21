"""Operate one finite Numbers first-portrait packet from its reviewed Git inputs."""
import argparse
import json
import re
from pathlib import Path

import new_book_portraits as transactions

AUTH = transactions.AUTH
PORTRAITS = Path("production/portraits")
REGISTRY = Path("art-direction/character-registry/numbers-v1.json")
OWNER = "Sentinel_2c50552f8ef08191a4c52e96296f3971"
require = transactions.require

# Mark's December 20 recovery decision applies only to these two spent v1
# charges. Keep the original packet and its eight-person review intact.
RECOVERY_SCOPE = "20261217-numbers-eliasaph-abihail"
RECOVERY_AUTH_BLOB = "8b61c8715ed70878f76d1b8c1e64ee969723d3c6"
RECOVERY_CHARGES = {
    "zuriel-son-of-abihail": "29ea2418faabc9742722f577aeadfbd0bff8d5ccffa9d3c19203507ba026880f",
    "abihail-father-of-zuriel": "0a9b128f5e3650c12dbb808cee5f8e79692b72c51a92fa135564eb3465c96b80",
}
REPLACEMENT_SCOPE = "20261220-numbers-zuriel-abihail-replacement"
REPLACEMENT_AUTH_BLOB = "b813ddfad70a8f3b1fef1aa7ef824bad31929cc5"


def read(path):
    return json.loads(path.read_bytes())


def scope_paths(scope):
    require(re.fullmatch(r"[0-9]{8}-numbers-[a-z0-9-]+", scope), "Invalid Numbers packet ID")
    return AUTH / (scope + ".json"), AUTH / (scope + "-inputs.json"), PORTRAITS / scope


def roster(scope, *, expected_calls=8):
    auth_path, inputs_path, base = scope_paths(scope)
    auth, inputs = read(auth_path), read(inputs_path)
    require(auth["id"] == scope and auth["owner_message_id"] == OWNER
            and type(auth["max_calls"]) is int and auth["max_calls"] == expected_calls
            and type(auth["per_person"]) is int
            and auth["per_person"] == 1 and len(auth["batch"]) == 1, "Invalid authorization")
    batch = auth["batch"][0]
    ids = batch["ids"]
    require(batch["book"] == "numbers" and batch["registry"] == str(REGISTRY)
            and len(ids) == len(set(ids)) == 8, "Invalid finite Numbers roster")
    require(inputs["scope"] == scope and len(inputs["groups"]) == 1, "Invalid input group")
    rows = inputs["groups"][0]
    require([r["person_id"] for r in rows] == ids, "Input order differs from authorization")
    registry = read(REGISTRY)["people"]
    registry_blob = transactions.blob(REGISTRY.read_bytes())
    for row in rows:
        person_id = row["person_id"]
        person = registry[person_id]
        require(row["registry"] == str(REGISTRY) and row["registry_blob"] == registry_blob
                and row["profile_pointer"] == f"/people/{person_id}/profile"
                and person["profile"]["version"] == 1 and row["name"] == person["name"]
                and row["reference"] in person["anchors"] and row["prompt"].strip(), "Invalid pinned profile")
    return {r["person_id"]: r for r in rows}


def excluded(base):
    legacy = read(PORTRAITS / "ledger.json")["assignments"]
    ids = set(legacy) | {r.get("person_id") for r in legacy.values()}
    for hold in (PORTRAITS / "keys").glob("*/owner-hold.json"):
        ids.update(row["person_id"] for row in read(hold)["decisions"])
    for kind in ("charges", "receipts", "originals"):
        ids.update(p.stem for p in PORTRAITS.glob(f"*/{kind}/*") if p.parent.parent != base)
    ids.update(RECOVERY_CHARGES)
    return ids


def verify_saved(base, person):
    charge_path = base / "charges" / (person + ".json")
    receipt = read(base / "receipts" / (person + ".json"))
    pin = receipt["original"]
    original = Path(pin["path"])
    require(receipt["person_id"] == person and receipt["dispatch_id"] == read(charge_path)["dispatch_id"]
            and receipt["charge_sha256"] == transactions.digest(charge_path.read_bytes())
            and original.parent == base / "originals" and original.stem == person
            and original.stat().st_size == pin["bytes"]
            and transactions.digest(original.read_bytes()) == pin["sha256"], "Invalid receipt")


def replacement_authorization():
    path = AUTH / (REPLACEMENT_SCOPE + ".json")
    auth = transactions.pinned(path, REPLACEMENT_AUTH_BLOB)
    require(auth["id"] == REPLACEMENT_SCOPE and auth["original_scope"] == RECOVERY_SCOPE
            and auth["per_person"] == 1 and auth["max_calls"] == len(auth["dispositions"])
            and len(auth["dispositions"]) <= 2, "Invalid replacement authorization")
    decisions = {row["person_id"]: row for row in auth["dispositions"]}
    require(len(decisions) == len(auth["dispositions"]) and decisions.keys() <= RECOVERY_CHARGES.keys(),
            "Unexpected replacement identity")
    for person, decision in decisions.items():
        require(decision["initial_charge_sha256"] == RECOVERY_CHARGES[person]
                and decision["initial_dispatch_id"] == f"{RECOVERY_SCOPE}-{person}-v1"
                and decision["initial_disposition"] == "abandoned"
                and decision["initial_provider_outcome"] == "unknown", "Invalid initial disposition")
    return decisions


def replacement_row(base, rows, person):
    decisions = replacement_authorization()
    require(base.name == RECOVERY_SCOPE and person in decisions, "No replacement authorization")
    decision = decisions[person]
    charge = base / "charges" / (person + ".json")
    require(transactions.digest(charge.read_bytes()) == decision["initial_charge_sha256"],
            "Changed initial charge")
    initial = read(charge)
    require(initial["dispatch_id"] == decision["initial_dispatch_id"]
            and all(initial[k] == v for k, v in rows[person].items())
            and initial["prompt_sha256"] == transactions.digest(rows[person]["prompt"].encode()),
            "Changed initial dispatch inputs")
    return dict(rows[person], replaces_dispatch_id=decision["initial_dispatch_id"],
                replaces_charge_sha256=decision["initial_charge_sha256"],
                replacement_authorization_blob=REPLACEMENT_AUTH_BLOB)


def validate_replacement_charge_record(base, rows, person):
    row = replacement_row(base, rows, person)
    record = read(base / "replacements" / "charges" / (person + ".json"))
    require(all(record[k] == v for k, v in row.items())
            and record["scope"] == REPLACEMENT_SCOPE
            and record["dispatch_id"] == f"{REPLACEMENT_SCOPE}-{person}-v1"
            and record["prompt_sha256"] == transactions.digest(row["prompt"].encode()),
            "Invalid replacement charge")
    return row


def validate_replacements(base):
    replacement = base / "replacements"
    if not replacement.exists():
        return
    decisions = replacement_authorization()
    rows = roster(RECOVERY_SCOPE)
    charges = {p.stem for p in (replacement / "charges").glob("*.json")}
    receipts = {p.stem for p in (replacement / "receipts").glob("*.json")}
    originals = list((replacement / "originals").glob("*"))
    require(receipts <= charges <= decisions.keys() and len(originals) == len(receipts)
            and {p.stem for p in originals} == receipts, "Unexpected replacement evidence")
    for person in charges:
        validate_replacement_charge_record(base, rows, person)
        if person in receipts:
            verify_saved(replacement, person)


def selected_base(base, person):
    """A spent replacement selects that attempt even if an earlier return arrives later."""
    replacement = base / "replacements"
    if base.name == RECOVERY_SCOPE and (replacement / "charges" / (person + ".json")).exists():
        return replacement
    return base


def validate_recovery_hold(base, ids, receipts):
    """An earlier packet may have missing receipts only for the pinned holds."""
    require(base.name == RECOVERY_SCOPE and receipts <= ids
            and RECOVERY_CHARGES.keys() <= ids
            and ids - receipts <= RECOVERY_CHARGES.keys(),
            "Another Numbers packet is unfinished")
    auth_path, _, _ = scope_paths(base.name)
    require(transactions.blob(auth_path.read_bytes()) == RECOVERY_AUTH_BLOB,
            "Changed recovery packet authorization")
    charges = {p.stem for p in (base / "charges").glob("*.json")}
    originals = list((base / "originals").glob("*"))
    require(charges == ids and len(originals) == len(receipts)
            and {p.stem for p in originals} == receipts, "Unexpected recovery packet evidence")
    for person, expected in RECOVERY_CHARGES.items():
        require(transactions.digest((base / "charges" / (person + ".json")).read_bytes()) == expected,
                "Changed recovery-held charge")
    for person in receipts:
        verify_saved(base, person)
    validate_replacements(base)


def validate_replacement_admission(base, rows, person):
    replacement_row(base, rows, person)
    receipts = {p.stem for p in (base / "receipts").glob("*.json")}
    validate_recovery_hold(base, rows.keys(), receipts)
    require(person not in receipts and not any((base / "originals").glob(person + ".*")),
            "Earlier original recovered; use it")
    replacement = base / "replacements"
    require(not (replacement / "charges" / (person + ".json")).exists(),
            "Replacement attempt already spent")
    _, inputs_path, _ = scope_paths(RECOVERY_SCOPE)
    review = read(replacement / "review.json")
    require(review["scope"] == REPLACEMENT_SCOPE and review["decision"] == "approved" and review["reviewer"]
            and review["authorization_blob"] == REPLACEMENT_AUTH_BLOB
            and review["inputs_blob"] == transactions.blob(inputs_path.read_bytes())
            and review["adapter_sha256"] == transactions.digest(Path(__file__).read_bytes())
            and review["legacy_adapter_sha256"] == transactions.digest(transactions.ADAPTER.read_bytes()),
            "Independent replacement review missing or stale")


def validate_charge(scope, rows, person):
    require(person not in RECOVERY_CHARGES, "Recovery-held portrait cannot be charged")
    auth_path, inputs_path, base = scope_paths(scope)
    review = read(base / "review.json")
    require(review["scope"] == scope and review["decision"] == "approved" and review["reviewer"]
            and review["authorization_blob"] == transactions.blob(auth_path.read_bytes())
            and review["inputs_blob"] == transactions.blob(inputs_path.read_bytes())
            and review["adapter_sha256"] == transactions.digest(Path(__file__).read_bytes())
            and review["legacy_adapter_sha256"] == transactions.digest(transactions.ADAPTER.read_bytes()),
            "Independent review missing or stale")
    blocked = excluded(base)
    eligible = [p for p, profile in read(REGISTRY)["people"].items() if "profile" in profile and p not in blocked]
    require(eligible[:8] == list(rows), "Live first eight differ from authorization")
    charged = {p.stem for p in (base / "charges").glob("*.json")}
    receipts = {p.stem for p in (base / "receipts").glob("*.json")}
    originals = {p.stem for p in (base / "originals").glob("*")}
    require(receipts <= charged <= rows.keys() and originals == receipts, "Unexpected packet evidence")
    order = list(rows)
    require(charged == set(order[:len(charged)]) and len(charged) < len(order)
            and person == order[len(charged)], "Not the next unused first portrait")
    for existing in PORTRAITS.glob("*/review.json"):
        if existing.parent == base or not re.fullmatch(r"[0-9]{8}-numbers-[a-z0-9-]+", existing.parent.name):
            continue
        other_path, _, _ = scope_paths(existing.parent.name)
        other_ids = set(read(other_path)["batch"][0]["ids"])
        other_receipts = {p.stem for p in (existing.parent / "receipts").glob("*.json")}
        if existing.parent.name == RECOVERY_SCOPE:
            validate_recovery_hold(existing.parent, other_ids, other_receipts)
        else:
            require(other_ids == other_receipts, "Another Numbers packet is unfinished")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--scope", required=True)
    actions = parser.add_subparsers(dest="action", required=True)
    actions.add_parser("status")
    actions.add_parser("charge").add_argument("person")
    actions.add_parser("replacement-charge").add_argument("person")
    for action in ("save", "replacement-save"):
        save = actions.add_parser(action)
        for name in ("person", "source", "commit"):
            save.add_argument(name)
    args = parser.parse_args()
    rows = roster(args.scope)
    _, _, base = scope_paths(args.scope)
    # The original adapter binds these fields once per command-line process.
    # Reuse its exclusive-create and exact-byte save path with the new packet.
    transactions.BASE = base
    transactions.SCOPE = args.scope
    if args.action == "charge":
        transactions.load_review = lambda: validate_charge(args.scope, rows, args.person)
        transactions.charge(rows[args.person])
    elif args.action == "save":
        transactions.save(rows[args.person], args.source, args.commit)
    elif args.action == "replacement-charge":
        row = replacement_row(base, rows, args.person)
        transactions.BASE = base / "replacements"
        transactions.SCOPE = REPLACEMENT_SCOPE
        transactions.load_review = lambda: validate_replacement_admission(base, rows, args.person)
        transactions.charge(row)
    elif args.action == "replacement-save":
        row = validate_replacement_charge_record(base, rows, args.person)
        transactions.BASE = base / "replacements"
        transactions.SCOPE = REPLACEMENT_SCOPE
        source_hash = transactions.digest(Path(args.source).read_bytes())
        require(all(transactions.digest(path.read_bytes()) != source_hash
                    for path in (base / "originals").glob("*")), "Original already used in initial packet")
        transactions.save(row, args.source, args.commit)
    else:
        if args.scope == RECOVERY_SCOPE:
            validate_recovery_hold(base, rows.keys(), {p.stem for p in (base / "receipts").glob("*.json")})
        for person in rows:
            state = "eligible"
            selected = selected_base(base, person)
            charge_path = selected / "charges" / (person + ".json")
            receipt_path = selected / "receipts" / (person + ".json")
            if charge_path.exists():
                state = "replacement-charged" if selected != base else "charged"
            if args.scope == RECOVERY_SCOPE and person in RECOVERY_CHARGES and selected == base:
                require(charge_path.is_file()
                        and transactions.digest(charge_path.read_bytes()) == RECOVERY_CHARGES[person],
                        "Missing or changed recovery-held charge")
                state = "recovery-hold"
            if receipt_path.exists():
                verify_saved(selected, person)
                state = "saved"
            print(person, state)


if __name__ == "__main__":
    main()
