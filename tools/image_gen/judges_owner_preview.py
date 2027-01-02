"""Read-only comparison of the December baseline and the verified Judges 07 decision."""

import argparse
from hashlib import sha256
import json
from pathlib import Path


PERSON = "judges/concubine-from-bethlehemjudah"
ASSET = PERSON + "/portraits/adult/primary/v001"
SOURCE = "visual-bible/concubine-from-bethlehemjudah-adult/v001"
PROMPT = "fab958ebc8cd15b3eb530d0a3e6a343ab9be384966e75fdc0a0437a569bcaba0"
IMAGE = "9a8c0ac88cb09be06824b6104aa08f1c985923bbcd53d94e79ab68a7b0cfc5ff"
BATCH = "58d7e09772eefc7c311f76e3f2c25ba36130f06d485336d933bc0147c4cb4f73"
PINS = "285805854614d7aba042dce800f57a2a69021290e3b3c9ca011f71ad1f9be422"
VOTES = "dc3479fcca9c8dff46106ee64e1fe039da8d7ff9a24c6404da92d7c5284f0af2"


def preview(catalog, holds):
    """Compare only the verified v001. Never write a catalog, vote, job or release."""
    if catalog["as_of"] != "2026-12-31T01:52:36Z" or ASSET in holds:
        raise ValueError("Recheck the checkpoint and owner holds")
    person, = [r for r in catalog["characters"] if r["id"] == PERSON]
    if (person["state"] != "escalated" or person.get("preferred_portraits")
            or person.get("approved_revisions")):
        raise ValueError("Reconcile the newer selection")
    version, = person["portraits"]
    if (version["asset_id"] != ASSET or version["source_id"] != SOURCE
            or version["stage"] != "adult" or version["slot"] != "primary"
            or version["version"] != "v001" or version["sheet"] != "Judges 07"
            or version["authority"] != "Delegated reviewer"
            or version["decision"] != "escalated" or version["sha256"] not in (None, IMAGE)
            or version["prompt_sha256"] != PROMPT
            or sha256(version["prompt"].encode()).hexdigest() != PROMPT):
        raise ValueError("Reconcile the exact original before preview")
    return {
        "asset": ASSET, "image_sha256": IMAGE,
        "baseline": {"authority": version["authority"], "decision": version["decision"]},
        "verified_review": {"authority": "Owner", "decision": "approve",
                            "batch": BATCH, "pins_sha256": PINS, "votes_sha256": VOTES},
        "preview_only": True,
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("inventory", type=Path)
    args = parser.parse_args()
    register = Path(__file__).resolve().parents[2] / "docs/section-review/owner-revisions.json"
    print(json.dumps(preview(json.loads(args.inventory.read_bytes()),
                             json.loads(register.read_bytes())), indent=2))
