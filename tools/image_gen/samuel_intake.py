"""Continue the pinned Ruth inventory through 1 Samuel without admitting any work."""

import argparse
import json
import re
import sys
from graphlib import CycleError, TopologicalSorter
from hashlib import sha256
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(Path(__file__).resolve().parent))
import joshua_intake as joshua
import judges_intake as judges
import ruth_intake as ruth
from guide_admission import check, classify

INTAKE = judges.DIR / "1-samuel.json"
INTAKE_SHA = "abbe7eeb2abf56da571d4b2fb954798df536ae385901250c8ca3c93b724a0018"
ROLES = {"mother", "father"}
SLUG = r"[a-z0-9]+(?:-[a-z0-9]+)*"


def passages(raw):
    check(sha256(raw).hexdigest() == joshua.PCE_SHA, "Changed Scripture")
    rows = [
        line.split(" ", 2)
        for line in raw.decode("cp1252").splitlines()
        if line.startswith("1Sa ")
    ]
    text = {ref: verse for _, ref, verse in rows}
    check(len(rows) == len(text) == 810, "Reconcile the 1 Samuel source")
    return text


def anchor(row, text):
    refs, wording = row["anchors"], row["wording"]
    match = re.compile(r"(?<!\w)" + re.escape(wording) + r"(?!\w)")
    check(
        wording.strip()
        and refs
        and len(refs) == len(set(refs))
        and all(match.search(text.get(ref, "")) for ref in refs),
        f"Check 1 Samuel wording for {wording}",
    )


def check_family(rows, people, text, earlier):
    """Allow either known parent. A later occurrence can supplement a prior link."""
    graph = {r["child"]: {k: r[k] for k in ROLES & r.keys()} for r in earlier}
    seen = set()
    for r in rows:
        child = r["child"]
        roles = ROLES & r.keys()
        refs = r["anchors"]
        check(
            child in people
            and child not in seen
            and roles
            and roles == r["traits"].keys()
            and r.get("reference_stages", {}).keys() <= roles
            and all(r[role] in people and r["traits"][role].strip() for role in roles)
            and refs
            and len(set(refs)) == len(refs)
            and set(refs) <= set(text),
            f"Unverified family for {child}",
        )
        seen.add(child)
        parents = graph.setdefault(child, {})
        for role in roles:
            check(parents.get(role, r[role]) == r[role], "Conflicting earlier parent")
            parents[role] = r[role]
        check(len(set(parents.values())) == len(parents), "Repeated parent")
    try:
        TopologicalSorter({k: v.values() for k, v in graph.items()}).prepare()
    except CycleError:
        raise ValueError("Family cycle in 1 Samuel") from None


def check_people(data, text, prior, reserved):
    new, reused, unresolved = data["candidates"], data["reused"], data["holds"]
    check(
        not new.keys() & (reserved | unresolved.keys()),
        "Reconcile a duplicate 1 Samuel identity",
    )
    for key, row in new.items():
        anchor(row, text)
        check(
            re.fullmatch(SLUG, key)
            and re.fullmatch(SLUG, row["stage_id"])
            and row["name"].strip()
            and row["note"].strip()
            and row["appearance"].strip()
            and row.get("portrait_anchor", row["anchors"][0]) in row["anchors"],
            f"Incomplete portrait proposal for {key}",
        )
        for later in row.get("later", []):
            anchor(later, text)
            check(later["note"].strip(), "Explain the later occurrence")
    check(reused.keys() <= prior, "Resolve unknown returning person")
    for rows in reused.values():
        check(rows, "Missing earlier identity evidence")
        for row in rows:
            anchor(row, text)
            check(row["note"].strip(), "Missing occurrence rationale")
    people = {"1-samuel/" + key for key in new} | reused.keys()
    for spelling, row in data["aliases"].items():
        anchor(row, text)
        check(
            row["identity"] in people
            and spelling == row["wording"]
            and spelling.lower() not in new,
            "Ambiguous 1 Samuel alias",
        )
    for row in unresolved.values():
        anchor(row, text)
        check(row["reason"].strip(), "Explain unresolved evidence")
    for person, question in data["family_questions"].items():
        check(person in people and question in unresolved, "Missing family question")
    return people


def check_studies(data, text):
    stages = {"1-samuel/" + k: {v["stage_id"]} for k, v in data["candidates"].items()}
    youth = data["david"]
    anchor(youth, text)
    check(
        youth["identity"] == "ruth/david"
        and youth["stage_id"] == "youth"
        and youth["identity"] in data["reused"]
        and youth["appearance"].strip(),
        "Keep David's original identity",
    )
    stages.update({"ruth/david": {"youth"}, "ruth/jesse-father-of-david": {"adult"}})
    for item in data["later_studies"]:
        anchor(item, text)
        known = stages.get(item["identity"], set())
        stage = item["stage_id"]
        check(
            item["after"] in known
            and stage not in known
            and re.fullmatch(SLUG, stage)
            and item["appearance"].strip()
            and item["note"].strip(),
            "Check age sequence",
        )
        known.add(stage)
    for row in data["parentage"]:
        for role, stage in row.get("reference_stages", {}).items():
            check(
                stage in stages.get(row[role], set()), "Unknown family reference stage"
            )


def inventory(history, root=ROOT):
    prior = ruth.inventory(history, root)
    data = judges.read((root / INTAKE).read_bytes(), INTAKE_SHA)
    check(
        prior["next_chapter"] == "1 Samuel 1"
        and prior["total_chapters_reviewed"] == 236
        and prior["intake_sha256"] == data["previous"],
        "Reconcile Ruth boundary",
    )
    text = passages((root / joshua.PCE).read_bytes())
    check(
        data["book"] == "1 Samuel"
        and data["schema"] == 1
        and data["source"]
        == {"path": joshua.PCE, "sha256": joshua.PCE_SHA, "verses": len(text)},
        "Unexpected 1 Samuel source",
    )
    joshua.coverage(text, data["chapters"], 0, 31)
    earlier = judges.inventory(history, root)
    old = classify(json.loads(history)["records"])
    known = (
        set(old)
        | {"judges/" + k for k in earlier["candidates"]}
        | {"ruth/" + k for k in prior["candidates"]}
    )
    reserved = (
        {k.split("/")[1] for k in known}
        | prior["holds"].keys()
        | earlier["holds"].keys()
    )
    people = check_people(data, text, known, reserved)
    check_family(data["parentage"], people, text, prior["parentage"])
    check_studies(data, text)
    return dict(
        data,
        verses_reviewed=len(text),
        chapters_reviewed=len(data["chapters"]),
        total_chapters_reviewed=prior["total_chapters_reviewed"]
        + len(data["chapters"]),
        next_chapter="2 Samuel 1",
        history_sha256=prior["history_sha256"],
        intake_sha256=INTAKE_SHA,
        render_authorized=False,
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("history", type=Path)
    args = parser.parse_args()
    try:
        report = inventory(args.history.read_bytes())
    except (KeyError, OSError, ValueError) as exc:
        parser.error(str(exc))
    print(
        f"1 Samuel 1–31 · {report['verses_reviewed']} verses · {report['total_chapters_reviewed']}/929 chapters · next {report['next_chapter']}"
    )
    print(
        f"New identities {len(report['candidates'])} · returning keys {len(report['reused'])} · unresolved entries {len(report['holds'])}"
    )
    print("Inventory only · no rendering authority · SHA-256", INTAKE_SHA)


if __name__ == "__main__":
    main()
