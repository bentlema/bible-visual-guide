"""Resolve Judges against the frozen import and Joshua before drafting independent portraits."""

import argparse
import json
import os
import re
import sys
from hashlib import sha256
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(Path(__file__).resolve().parent))
import guide_intake as guide
import joshua_intake as joshua
from guide_admission import check, classify

DIR = Path(joshua.INTAKE).parent
INDEX = "judges.json"
INDEX_SHA = "46acb39839ae30605ee525065401e6be4e0993be740bcae700a4c8d69ec09f7d"


def digest(data):
    return sha256(guide.encode(data)).hexdigest()


def read(raw, expected):
    check(sha256(raw).hexdigest() == expected, "Changed editorial input")
    return json.loads(raw)


def passages(raw):
    check(sha256(raw).hexdigest() == joshua.PCE_SHA, "Changed Scripture")
    rows = [
        line.split(" ", 2)
        for line in raw.decode("cp1252").splitlines()
        if line.startswith("Jg ")
    ]
    verses = {ref: line for _, ref, line in rows}
    check(len(rows) == len(verses) == 618, "Check the Judges text")
    return verses


def anchor(row, verses):
    text, refs = row["wording"], row["anchors"]
    check(text.strip() and refs and len(refs) == len(set(refs)), "Invalid occurrence")
    exact = re.compile(r"(?<!\w)" + re.escape(text) + r"(?!\w)")
    for ref in refs:
        check(exact.search(verses.get(ref, "")), f"Check {text} at Judges {ref}")


def editorial(root):
    directory = root / DIR
    index = read((directory / INDEX).read_bytes(), INDEX_SHA)
    check(index["previous"] == joshua.INTAKE_SHA, "Check Joshua boundary")
    return {
        key: [
            read((directory / file).read_bytes(), pin)
            for file, pin in index[key].items()
        ]
        for key in ("inventory", "rosters")
    }


def inventory(history, root=ROOT):
    prior = joshua.inventory(history, root)
    check(
        prior["next_chapter"] == "Judges 1" and prior["total_chapters_reviewed"] == 211,
        "Reconcile the previous chapter boundary",
    )
    text = passages((root / joshua.PCE).read_bytes())
    records = json.loads(history)["records"]
    existing = classify(records)
    known = {r["id"][7:] for r in records if r["kind"] == "person"}
    sections = editorial(root)["inventory"]
    chapters, returns, new, holds = {}, {}, {}, {}
    for section in sections:
        check(not chapters.keys() & section["chapters"].keys(), "Overlapping chapters")
        chapters.update(section["chapters"])
        for kind in ("candidates", "holds", "reused"):
            for key, row in section[kind].items():
                anchor(row, text)
                check(
                    all(
                        ref.split(":")[0] in section["chapters"]
                        for ref in row["anchors"]
                    ),
                    "Occurrence outside chapter range",
                )
                check(
                    row["reason" if kind == "holds" else "note"].strip(),
                    "Missing rationale",
                )
                if kind == "reused":
                    returns.setdefault(key, []).append(row)
                    continue
                check(
                    re.fullmatch("[a-z0-9]+(-[a-z0-9]+)*", key)
                    and key not in new
                    and key not in holds,
                    "Duplicate or invalid identity " + key,
                )
                if kind == "holds":
                    holds[key] = row
                else:
                    check(
                        key not in known
                        and row["name"].strip()
                        and row["stage_id"].strip(),
                        "Reconcile existing person or missing profile " + key,
                    )
                    new[key] = row
    joshua.coverage(text, chapters, 0, 21)
    for key in returns:
        check(
            key in existing or (key.startswith("judges/") and key[7:] in new),
            "Unresolved return " + key,
        )
    return dict(
        book="Judges",
        chapters_reviewed=len(chapters),
        verses_reviewed=len(text),
        total_chapters_reviewed=211 + len(chapters),
        next_chapter="Ruth 1",
        history_sha256=prior["history_sha256"],
        previous=prior["intake_sha256"],
        intake_sha256=INDEX_SHA,
        chapters=chapters,
        candidates=new,
        holds=holds,
        reused=returns,
        render_authorized=False,
    )


def compile_rosters(rosters, report):
    """Only hand-selected independent adults. Other appearances remain editorial work."""
    check(1 <= len(rosters) <= 3, "Expected one to three sheets")
    seen, groups = set(), []
    for roster in rosters:
        check(1 <= len(roster) <= 8, "Check sheet size")
        items = []
        for brief in roster:
            key = brief["identity"]
            pid = key.removeprefix("judges/")
            check(
                key == "judges/" + pid
                and pid in report["candidates"]
                and pid not in seen,
                "Unknown or repeated new person",
            )
            seen.add(pid)
            row = report["candidates"][pid]
            check(
                brief["stage_id"] == row["stage_id"]
                and row["stage_id"]
                in ("adult", "young-adult", "older-adult", "middle-adult")
                and brief["reference"] in {"Judges " + ref for ref in row["anchors"]},
                "Check age or Scripture reference for " + key,
            )
            check(
                all(
                    brief[k].strip()
                    for k in ("subject_direction", "setting_direction", "composition")
                ),
                "Incomplete portrait direction",
            )
            person = dict(
                identity=key,
                name=row["name"],
                reference=brief["reference"],
                appearance=brief["subject_direction"],
                region=brief["setting_direction"],
                family_cues=[],
                family_note=row["note"],
            )
            profile = dict(version=1, source=row, art_direction=brief)
            records = {
                "person:" + pid: {"occurrences": {"judges": {"profile": profile}}}
            }
            item = guide.request(
                brief, person, report, records, roster_sha=digest(roster), replay_frozen=True
            )
            items.append(item)
        groups.append(items)
    return groups


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("history", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    os.umask(0o077)
    try:
        report = inventory(args.history.read_bytes())
        groups = compile_rosters(editorial(ROOT)["rosters"], report)
        args.output.mkdir(mode=0o700)
        for name, value in (("inventory.json", report), ("requests.json", groups)):
            with (args.output / name).open("xb") as out:
                out.write(guide.encode(value))
        print("Judges 1–21 · 618 verses · 232/929 chapters · next Ruth 1")
        print(
            "New identities",
            len(report["candidates"]),
            "· returning keys",
            len(report["reused"]),
            "· unresolved entries",
            len(report["holds"]),
        )
        print(
            "Draft only · roster sizes",
            list(map(len, groups)),
            "· requests SHA-256",
            digest(groups),
        )
    except (OSError, KeyError, ValueError) as error:
        parser.error(str(error))


if __name__ == "__main__":
    main()
