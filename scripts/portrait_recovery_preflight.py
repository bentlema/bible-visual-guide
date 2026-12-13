"""Read-only issue 21 diagnostic. Not an authorization or scheduler."""
import argparse
import json
from pathlib import Path


def classify(manifest, ledger):
    """Identify candidate next work without changing any state or releasing a slot."""
    ids = [entry["person_id"] for entry in manifest["entries"]]
    if len(ids) != len(set(ids)) or len(ids) != manifest["total"]:
        raise ValueError("Invalid manifest identities")
    rows = ledger["assignments"]
    if not set(rows) <= set(ids):
        raise ValueError("Ledger outside manifest")
    states = {"assigned", "claimed", "reserved", "dispatched", "saved", "spent", "spent-no-original"}
    if any(row["state"] not in states for row in rows.values()):
        raise ValueError("Unknown ledger state")
    slots = {}
    for worker in ("000004", "000005"):
        assigned = [(person, row) for person, row in rows.items() if row["worker"] == worker]
        outstanding = [person for person, row in assigned if row["state"] != "saved"]
        incomplete = [person for person, row in assigned if row["state"] == "saved"
                      and not all(row.get(key) for key in ("dispatch", "proof", "original", "receipt", "run"))]
        slots[worker] = {
            "outstanding": outstanding,
            "incomplete_saved_metadata": incomplete,
            "candidate_for_independent_recovery_review": bool(assigned) and not outstanding and not incomplete,
        }
    return {"unassigned": [person for person in ids if person not in rows],
            "slots": slots, "authorization": False}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parents[1])
    root = parser.parse_args().root / "production" / "portraits"
    data = classify(json.loads((root / "manifest.json").read_text()),
                    json.loads((root / "ledger.json").read_text()))
    print(json.dumps(data, indent=2))


if __name__ == "__main__":
    main()
