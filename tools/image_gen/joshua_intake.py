"""Continue editorial coverage of Joshua without editing the sealed release registry."""

import argparse
import json
import re
import sys
from hashlib import sha256
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(Path(__file__).resolve().parent))
try:
    from guide_admission import REVIEWED, check, classify
finally:
    sys.path.pop(0)

PCE = "source/data/TEXT-PCE.txt"
PCE_SHA = "ff6be20054adb077ab4e3ba27268a81ad9bf17fed02009393f5ce237f9c424e5"
INTAKE = "art-direction/character-registry/intake/joshua-16-24.json"
INTAKE_SHA = "c9aa265f67213d7e647335f24f3776af0c15e7029cc52116221dda7907bf2511"


def reviewed_notes(raw):
    # Wording alone cannot distinguish namesakes or validate identity decisions.
    check(sha256(raw).hexdigest() == INTAKE_SHA, "Changed Joshua intake")
    return json.loads(raw)


def passages(raw):
    check(sha256(raw).hexdigest() == PCE_SHA, "Changed Scripture")
    verses = {}
    for line in raw.decode("cp1252").splitlines():
        if line.startswith("Jos "):
            _, ref, verse = line.split(" ", 2)
            verses[ref] = verse
    return verses


def coverage(text, notes, previous, last):
    """Every new chapter must have a review and account for every verse, in order."""
    chapters = [str(n) for n in range(previous + 1, last + 1)]
    check(list(notes) == chapters, "Non-contiguous coverage")
    refs = []
    for ch in chapters:
        row = notes[ch]
        check(row["review"].strip() and row["verses"] > 0, "Missing chapter review")
        refs.extend(f"{ch}:{v}" for v in range(1, row["verses"] + 1))
    check(refs == list(text), "Chapter verse coverage mismatch")


def anchors(row, text):
    wording, refs = row["wording"], row["anchors"]
    check(wording.strip() and refs and len(set(refs)) == len(refs), "Invalid occurrence")
    pattern = re.compile(r"\b" + re.escape(wording) + r"\b")
    check(all(pattern.search(text.get(ref, "")) for ref in refs), "Unmatched Joshua wording")
    return ["Joshua " + ref for ref in refs]


def reuse(mentions, people, decisions, text):
    result = {}
    for key, row in mentions.items():
        check(
            key in people and decisions.get(key) == "approved" and row["note"].strip(),
            "Unknown or unapproved returning person",
        )
        result[key] = {
            "anchors": anchors(row, text),
            "approved_version": people[key]["approved_version"],
        }
    return result


def inventory(history, root=ROOT):
    """Validate the continuation against the original imported checkpoint and PCE."""
    check(sha256(history).hexdigest() == REVIEWED, "Unrecognized history digest")
    rows = json.loads(history)["records"]
    books = {r["id"]: r for r in rows if r["kind"] == "book"}
    paused = books["book:joshua"]
    previous = paused["chapters"]
    raw = (root / INTAKE).read_bytes()
    data = reviewed_notes(raw)
    text = passages((root / PCE).read_bytes())
    check(
        data["book"] == "Joshua"
        and data["version"] == 1
        and paused["source"]["sha256"] == data["base_registry_sha256"]
        and data["source"]
        == {"path": PCE, "sha256": PCE_SHA, "encoding": "Windows-1252", "verses": len(text)}
        and data["coverage"]
        == {"from_chapter": previous + 1, "through_chapter": 24, "status": "complete"},
        "Incompatible Joshua continuation",
    )
    new = {ref: verse for ref, verse in text.items() if int(ref.split(":")[0]) > previous}
    coverage(new, data["chapters"], previous, 24)
    people = {
        r["origin"] + "/" + r["id"].removeprefix("person:"): r
        for r in rows
        if r["kind"] == "person"
    }
    reused = reuse(data["reused"], people, classify(rows), new)
    for note in data["holds"].values():
        anchors(note, new)
        check(note["reason"].strip() and note.get("references"), "Unexplained question")
        if "compare_with" in note:
            target = note["compare_with"]
            check(target in people and target not in reused, "Unresolved name treated as a return")
    check(
        "exodus/joshua" in reused
        and data["age_notes"]["exodus/joshua"]["age_at_death"] == 110
        and "an hundred and ten years old" in new["24:29"],
        "Wrong Joshua age anchor",
    )
    # This continuation contains no new profiles. A new one needs its own reviewed
    # identity, appearance and family evidence before joining a future roster.
    check(data["candidates"] == [], "Unreviewed new identity")
    return {
        "book": "Joshua",
        "through_chapter": 24,
        "chapters_reviewed": len(data["chapters"]),
        "verses_reviewed": len(new),
        "total_chapters_reviewed": sum(r["chapters"] for r in books.values())
        + len(data["chapters"]),
        "next_chapter": "Judges 1",
        "history_sha256": REVIEWED,
        "intake_sha256": INTAKE_SHA,
        "reused": reused,
        "holds": data["holds"],
        "age_notes": data["age_notes"],
        "candidates": [],
        "render_authorized": False,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("history", type=Path)
    args = parser.parse_args()
    try:
        report = inventory(args.history.read_bytes())
    except (OSError, KeyError, ValueError) as error:
        parser.error(str(error))
    report["reused"] = len(report["reused"])
    report["holds"] = sorted(report["holds"])
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
