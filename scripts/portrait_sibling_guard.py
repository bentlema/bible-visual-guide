"""Read-only ancestry check for a future serialized portrait publisher.

The caller supplies authenticated, independently validated transition records from
its own publication journal, including exact row bytes encoded as JSON objects.
This checks intervening Git history only. A successful return does not authorize
generation or replace an expected-head update, CI verification or live preflight.
"""
import hashlib
import json
import re
import subprocess

LEDGER = "production/portraits/ledger.json"


def require(condition, message):
    if not condition:
        raise ValueError(message)


def git(root, *args):
    return subprocess.check_output(["git", "--no-replace-objects", "-C", str(root), *args])


def unique_keys(pairs):
    result = {}
    for key, value in pairs:
        require(key not in result, "Duplicate ledger key")
        result[key] = value
    return result


def canonical(value):
    # Preserve type distinctions, including booleans versus integers.
    return json.dumps(value, sort_keys=True, allow_nan=False, ensure_ascii=True)


def blob(root, head, path):
    listing = git(root, "ls-tree", "-z", head, "--", path)
    require(listing.startswith(b"100644 blob ") and listing.endswith(b"\t" + path.encode() + b"\0"),
            "Expected a regular tracked file")
    return git(root, "show", head + ":" + path)


def ledger(root, head):
    return json.loads(blob(root, head, LEDGER), object_pairs_hook=unique_keys)


def verify_transition(root, base, head, person, row):
    return verify_group(root, base, head, {person: row})


def verify_group(root, base, head, changes):
    require(1 <= len(changes) <= 3, "Unexpected group size")
    require(git(root, "show", "-s", "--format=%P", head).decode().split() == [base], "Unexpected parent")
    previous = ledger(root, base)
    expected_changes = {("M", LEDGER)}
    for person, row in changes.items():
        verify_row(root, base, head, previous, expected_changes, person, row)
        previous["assignments"][person] = row
    parts = git(root, "diff-tree", "--no-commit-id", "--no-renames", "--name-status",
                "-r", "-z", base, head).decode().split("\0")[:-1]
    require(set(zip(parts[::2], parts[1::2])) == expected_changes, "Unexpected changed paths")
    current = ledger(root, head)
    require(canonical(current) == canonical(previous), "Unexpected ledger mutation")
    return current


def verify_row(root, base, head, previous, expected_changes, person, row):
    require(re.fullmatch("[a-z0-9-]+", person), "Invalid identity")
    before = previous["assignments"].get(person)
    if before is None:
        require(row["state"] == "dispatched" and row["assigned_from"] == base, "Invalid sibling charge")
    else:
        require(before["state"] == "dispatched" and row["state"] == "saved", "Invalid sibling save")
        for key, value in before.items():
            if key != "state":
                require(key in row and canonical(row[key]) == canonical(value), "Charge field changed")
        require(re.fullmatch("[a-f0-9]{32}", before["attempt"]), "Invalid attempt")
        original = row["original"]["path"]
        receipt = f"production/portraits/receipts/{person}-{before['attempt']}.json"
        require(original in {f"production/portraits/originals/{person}.{ext}" for ext in ("png", "jpg")}
                and row["receipt"]["path"] == receipt, "Invalid save paths")
        for pin in (row["original"], row["receipt"]):
            data = blob(root, head, pin["path"])
            require(type(pin["bytes"]) is int and len(data) == pin["bytes"]
                    and hashlib.sha256(data).hexdigest() == pin["sha256"], "Saved artifact differs")
            expected_changes.add(("A", pin["path"]))


def verify_sibling_history(root, charge_head, live_head, target, target_row, sibling_ids, journal):
    """Return the checked head. Journal maps commit SHA to (sibling ID, exact row)."""
    for head in (charge_head, live_head):
        require(re.fullmatch("[0-9a-f]{40}", head), "Expected a full commit SHA")
    require(target not in sibling_ids and target_row["state"] == "dispatched", "Invalid target")
    previous = ledger(root, charge_head)
    require(canonical(previous["assignments"].get(target)) == canonical(target_row), "Target charge mismatch")
    base = charge_head
    commits = git(root, "rev-list", "--reverse", "--first-parent", charge_head + ".." + live_head)
    for head in commits.decode().splitlines():
        parents = git(root, "show", "-s", "--format=%P", head).decode().split()
        require(parents == [base] and head in journal, "Unreviewed or divergent history")
        person, row = journal[head]
        require(person in sibling_ids and re.fullmatch("[a-z0-9-]+", person), "Unexpected sibling")
        verify_transition(root, base, head, person, row)
        base = head
    require(base == live_head, "Live head does not descend from the charge")
    return base
