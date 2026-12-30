"""Validate the Ruth inventory after Judges. This read-only tool grants no rendering authority."""

import argparse
import json
import re
import sys
from hashlib import sha256
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(Path(__file__).resolve().parent))
import joshua_intake as joshua
import judges_intake as judges
from guide_admission import check, classify

INTAKE = judges.DIR / "ruth.json"
INTAKE_SHA = "c9a3c2fd779e1af8d64e64e90a94491263eaee7bec8d3f86752051262da66f10"


def passages(raw):
    check(sha256(raw).hexdigest() == joshua.PCE_SHA, "Changed Scripture")
    rows = [
        line.split(" ", 2)
        for line in raw.decode("cp1252").splitlines()
        if line.startswith("Ru ")
    ]
    verses = {ref: verse for _, ref, verse in rows}
    check(len(rows) == len(verses) == 85, "Check the Ruth text")
    return verses


def anchor(row, text):
    wording, refs = row["wording"], row["anchors"]
    check(
        wording.strip() and refs and len(set(refs)) == len(refs),
        "Invalid Ruth occurrence",
    )
    exact = re.compile(r"(?<!\w)" + re.escape(wording) + r"(?!\w)")
    for ref in refs:
        check(exact.search(text.get(ref, "")), f"Check {wording} at Ruth {ref}")


def check_parentage(rows, people, text):
    """Keep the genealogy directed, with one parentage record per child."""
    parents = {}
    for row in rows:
        child = row["child"]
        relatives = [child, row["father"]]
        if "mother" in row:
            relatives.append(row["mother"])
        check(
            child not in parents
            and len(set(relatives)) == len(relatives)
            and set(relatives) <= people,
            f"Duplicate or unresolved parentage for {child}",
        )
        refs = row["anchors"]
        check(
            refs and len(refs) == len(set(refs)) and set(refs) <= text.keys(),
            "Missing family evidence",
        )
        parents[child] = relatives[1:]

    def visit(person, path):
        check(person not in path, f"Ancestry cycle at {person}")
        for parent in parents.get(person, ()):
            visit(parent, path | {person})

    for child in parents:
        visit(child, set())


def check_people(data, text, reserved, imported):
    new, holds, reused = data["candidates"], data["holds"], data["reused"]
    check(not new.keys() & (reserved | holds.keys()), "Existing or held Ruth identity")
    for name, rows in (("candidates", new), ("holds", holds), ("reused", reused)):
        for key, row in rows.items():
            anchor(row, text)
            check(
                row["reason" if name == "holds" else "note"].strip(),
                "Missing Ruth rationale",
            )
            if name == "reused":
                check(
                    imported.get(key) == "approved",
                    f"Reconcile returning identity {key}",
                )
            else:
                check(
                    re.fullmatch("[a-z0-9]+(-[a-z0-9]+)*", key), "Invalid Ruth identity"
                )
            if name == "candidates":
                check(
                    row["name"].strip() and row["stage_id"].strip(),
                    f"Incomplete identity {key}",
                )
    people = {"ruth/" + key for key in new} | reused.keys()
    for alias, row in data["aliases"].items():
        anchor(row, text)
        check(
            row["wording"] == alias
            and row["identity"] in people
            and alias.lower() not in new,
            f"Duplicate or unresolved alias {alias}",
        )
    check_parentage(data["parentage"], people, text)


def inventory(history, root=ROOT):
    prior = judges.inventory(history, root)
    data = judges.read((root / INTAKE).read_bytes(), INTAKE_SHA)
    check(
        prior["next_chapter"] == "Ruth 1"
        and prior["total_chapters_reviewed"] == 232
        and data["previous"] == prior["intake_sha256"],
        "Reconcile Judges boundary",
    )
    text = passages((root / joshua.PCE).read_bytes())
    check(
        data["book"] == "Ruth"
        and data["schema"] == 1
        and data["source"]
        == {"path": joshua.PCE, "sha256": joshua.PCE_SHA, "verses": len(text)},
        "Unexpected Ruth source",
    )
    joshua.coverage(text, data["chapters"], 0, 4)
    imported = classify(json.loads(history)["records"])
    reserved = (
        {key.split("/", 1)[1] for key in imported}
        | prior["candidates"].keys()
        | prior["holds"].keys()
    )
    check_people(data, text, reserved, imported)
    count = len(data["chapters"])
    return dict(
        data,
        chapters_reviewed=count,
        verses_reviewed=len(text),
        total_chapters_reviewed=prior["total_chapters_reviewed"] + count,
        next_chapter="1 Samuel 1",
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
    except (KeyError, OSError, ValueError) as error:
        parser.error(str(error))
    print(
        f"Ruth 1–4 · {report['verses_reviewed']} verses · {report['total_chapters_reviewed']}/929 chapters"
        f" · next {report['next_chapter']}"
    )
    print(
        f"New identities {len(report['candidates'])} · returning keys {len(report['reused'])}"
        f" · unresolved entries {len(report['holds'])}"
    )
    print("Inventory only · no rendering authority · SHA-256", INTAKE_SHA)


if __name__ == "__main__":
    main()
