"""Read-only first-portrait admission preview for the verified Guide import."""

import argparse
import json
import re
from collections import Counter, defaultdict
from hashlib import sha256
from pathlib import Path

REVIEWED = "66b94687f8a92e97a9160b38ebd4dd093ab2320f2d25d8a4ccdcadc6c8b62cba"
OUTCOMES = ("approved", "identity_hold", "reconcile", "candidate")
HISTORY = {"assignment", "charge", "replacement", "recovery", "retired"}


def check(ok, message):
    if not ok:
        raise ValueError(message)


def version_owner(row):
    """Identity and immutable creative version are both required for reuse."""
    pid = row["person_id"]
    suffix = f"{pid}/{row['stage_id']}/v{row['creative_version']:03d}"
    pin = row["original"]
    state = row["state"]
    check(
        row["id"] == "version:" + suffix
        and pin["key"] == f"people/individuals/{suffix}/original.png"
        and pin["bucket"]
        and pin["version_id"] not in (None, "", "null")
        and pin["bytes"] > 0
        and re.fullmatch("[0-9a-f]{64}", pin["sha256"])
        and state in ("historical", "held", "approved"),
        "Invalid version or original pin",
    )
    if state != "historical":
        decision = row.get("decision", {})
        check(
            decision.get("path") and re.fullmatch("[0-9a-f]{64}", decision.get("sha256", "")),
            "Missing decision pin",
        )
    return pid


def classify(records):
    """One disposition per canonical person. Never infer approval from profile text."""
    people, versions = {}, defaultdict(dict)
    touched, seen = set(), set()
    for row in records:
        uid, kind = row["id"], row["kind"]
        check(uid not in seen and uid.startswith(kind + ":"), "Duplicate or malformed history ID")
        seen.add(uid)
        if kind == "person":
            check(row["render_authorized"] is False, "Unexpected render authority")
            people[uid.removeprefix("person:")] = row
        elif kind == "version":
            versions[version_owner(row)][uid] = row["state"]
        elif kind in HISTORY and "person_id" in row:
            check(not row.get("replay_allowed"), "Unexpected replay authority")
            touched.add(row["person_id"])
    check((touched | versions.keys()) <= people.keys(), "Orphan history")

    results = {}
    for pid, person in people.items():
        origin = person["origin"]
        occurrences = person["occurrences"]
        check(
            origin in occurrences and "profile_ref" not in occurrences[origin],
            "Missing canonical profile",
        )
        for book, entry in occurrences.items():
            if book != origin:
                check(
                    entry.get("profile_ref") == f"{origin}-v1.json#/people/{pid}",
                    "Conflicting alias",
                )
        states = versions[pid]
        check(sorted(states) == sorted(person["versions"]), "Incomplete version history")
        selected = person["approved_version"]
        approved = [key for key, state in states.items() if state == "approved"]
        check(approved == ([] if selected is None else [selected]), "Conflicting approved version")
        if person["identity_hold"] is not None:
            disposition = "identity_hold"
        elif approved:
            disposition = "approved"
        elif states or pid in touched:
            disposition = "reconcile"
        else:
            disposition = "candidate"
        results[f"{origin}/{pid}"] = disposition
    return results


def candidate_notes(records, results):
    """Only suggest text cues. Neither direction of a link grants image access."""
    people = {
        r["origin"] + "/" + r["id"].removeprefix("person:"): r
        for r in records
        if r["kind"] == "person"
    }
    notes, links = {}, []
    for row in records:
        if row["kind"] == "continuity":
            catalog = row["catalog"]
            links.extend(catalog["links"])
            notes.update(catalog["people"])
    cues = defaultdict(list)
    for link in links:
        parent, child = link["parent"], link["child"]
        check(parent in results and child in results and parent != child, "Unknown family endpoint")
        for subject, relative, role in (
            (child, parent, link["relation"]),
            (parent, child, "child"),
        ):
            if results[subject] == "candidate" and results[relative] == "approved":
                cues[subject].append(
                    {
                        "relative": relative,
                        "role": role,
                        "trait": link["trait"],
                        "reference": link["reference"],
                        "approved_version": people[relative]["approved_version"],
                        "use": "editorial-only",
                    }
                )
    candidates = []
    for key in sorted(k for k, v in results.items() if v == "candidate"):
        row, note = people[key], notes[key]
        profile = row["occurrences"][row["origin"]]
        check(note["anchor"] in profile["anchors"], "Unmatched candidate anchor")
        candidates.append(
            {
                "identity": key,
                "name": profile["name"],
                "reference": note["anchor"],
                "appearance": profile["profile"]["appearance"],
                "family_note": note["family_note"],
                "family_cues": cues[key],
                "region": note["region"],
            }
        )
    return candidates, len(links)


def preview(raw):
    check(sha256(raw).hexdigest() == REVIEWED, "Unrecognized history digest")
    document = json.loads(raw)
    rows = document["records"]
    results = classify(rows)
    counts = Counter(results.values())
    candidates, link_count = candidate_notes(rows, results)
    stale = sum(
        row["approved_version"] is not None
        and row["occurrences"][row["origin"]].get("profile", {}).get("status")
        == "candidate pending owner review"
        for row in rows
        if row["kind"] == "person"
    )
    return {
        "history_sha256": REVIEWED,
        "preview_only": True,
        "render_authorized": False,
        "counts": {name: counts[name] for name in OUTCOMES},
        "family_links": link_count,
        "stale_profile_labels": stale,
        "candidates": candidates,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("history", type=Path)
    args = parser.parse_args()
    try:
        report = preview(args.history.read_bytes())
    except (OSError, ValueError, KeyError) as error:
        parser.error(str(error))
    print(json.dumps(report, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
