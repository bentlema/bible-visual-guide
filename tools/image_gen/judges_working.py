"""Offline working copies for the six completed Judges sheets. No jobs or grants."""
import argparse
from collections import Counter
from hashlib import sha256
import json
import os
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import judges_remaining as r
from guide_admission import check

# Positive decisions are explicit. A missing hold cannot imply approval.
APPROVED = {
    "abdon-the-pirathonite",
    "anath-father-of-shamgar",
    "mother-of-gideon",
    "ebed-father-of-gaal",
    "gilead-father-of-jephthah",
    "father-of-concubine-from-bethlehemjudah",
    "jabin-king-of-hazor-in-judges",
    "zeeb-prince-of-midian",
    "concubine-from-bethlehemjudah",
    "jair-the-gileadite-judge",
    "founder-of-micahs-images",
}


# Exact edits to pinned reference text, never to a narrative scene.
EDITS = {
    "attending to a distant sound": "at rest",
    "an intent, tight-lipped expression": "a focused, intense look",
    "a questioning expression": "a slight closed-mouth smirk",
    "answering the men at Ophrah": "at Ophrah",
    "Let his parted lips suggest a measured answer.": "Keep his lips closed and his gaze focused.",
    "an open, amused expression": "a subtle closed-mouth grin",
    "a full smile": "a gentle closed-mouth smile",
    "Show him hesitating before an answer.": "Give him a focused, intense look.",
    "recounting his dream": "who had the dream",
    "His mouth is slightly open in mid-sentence.": "Give him a focused, intense look with closed lips.",
    "interpreting his fellow’s dream": "who interpreted his fellow’s dream",
    "Let his eyes narrow in sudden recognition.": "Keep both eyes clearly visible and the lips closed.",
    "an attentive, slightly anxious look as if recalling names": "a focused, intense look",
    "a composed, almost questioning expression": "a gentle closed-mouth smile",
    "One eyebrow lifts in challenge.": "Lift his chin to level and give him a slight closed-mouth smirk.",
    "Her lowered eyes are bright with unshed tears and her lips are parted in a quiet appeal.":
        "Give her a focused, intense look with closed lips.",
    "a serious, uncertain expression": "a focused, intense look",
    "a delighted expression as a smile begins": "a gentle smile",
    "a friendly but distracted expression":
        "a gentle smile. Square both shoulders to the camera, with the chest facing forward",
    "Let him squint slightly in the light.": "Give him a focused look with both eyes clearly visible.",
    "reserved and inward-looking": "focused and intense",
    "attentive, with the brows slightly drawn together as he listens": "a gentle smile",
}


def working(root):
    source = r.j.editorial(root)
    report = {k: {pid: row for part in source["inventory"] for pid, row in part[k].items()}
              for k in ("candidates", "holds")}
    sheets = r.sheets(root)
    pending = {pid for group in r.DEFERRED for pid in group}
    holds = json.loads((root / "docs/section-review/owner-revisions.json").read_text(encoding="utf8"))
    held = {asset for asset in holds if asset.startswith("judges/")}
    rows, seen = [], Counter()
    for number, briefs in sheets.items():
        for brief in briefs:
            key = brief["identity"]
            pid, person = r.candidate(key, report)
            if pid in pending:
                continue
            check(person["stage_id"] == brief["stage_id"], "Stage changed")
            check(brief["reference"] in {"Judges " + v for v in person["anchors"]}, "Reference changed")
            asset = f"{key}/portraits/{brief['stage_id']}/primary/v001"
            subject = brief["subject_direction"]
            for old, new in EDITS.items():
                seen[old] += subject.count(old)
                subject = subject.replace(old, new)
            parents, cues = r.family(brief, report, set(report["candidates"]))
            family, _ = r.j.guide.family_direction(key, 1, cues)
            parts = [subject, family, brief["setting_direction"]]
            parts = [r.j.guide.portrait_expression(r.j.guide.front_subject(v)) for v in parts]
            if parents:
                parts.append("Use verified family images only for the indicated traits. "
                             "Keep an individual face and set pose and expression independently.")
            prompt = " ".join(v for v in [*parts, r.j.guide.STYLE, r.j.guide.FRONT_VIEW] if v)
            check((pid in APPROVED) != (asset in held), "Missing or conflicting decision " + pid)
            action = "retain-approved"
            if asset in held:
                action = "retain-v002" if key == "judges/samson" else "correction-study"
            rows.append(dict(sheet=number, original=asset, disposition=action,
                             passage=brief["reference"], prompt=prompt,
                             prompt_sha256=sha256(prompt.encode()).hexdigest(),
                             parents=brief["parents"],
                             held_parents=[parent for parent in brief["parents"].values()
                                           if any(v.startswith(parent + "/portraits/") for v in held)]))
    check(all(count == 1 for count in seen.values()), "Check source edits")
    check(len(rows) == len({v["original"] for v in rows}) == 41, "Check completed cohort")
    check(held == {v["original"] for v in rows if v["disposition"] != "retain-approved"}
          and len(held) == 30, "Reconcile owner decisions")
    return rows


def review_paths(rows):
    """Group dependencies for human review only. Never infer permission to send."""
    paths = {"independent": [], "verify-family": [], "replace-parent": []}
    corrections = {row["original"].split("/portraits/")[0] for row in rows
                   if row["disposition"] == "correction-study"}
    for row in rows:
        if row["disposition"] != "correction-study":
            continue
        parents = set(row["parents"].values())
        waiting = set(row["held_parents"])
        check(waiting == parents & corrections, "Reconcile held parent references")
        path = "replace-parent" if waiting else "verify-family" if parents else "independent"
        paths[path].append(row["original"])
    return paths


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    os.umask(0o077)
    records = working(r.j.ROOT)
    paths = review_paths(records)
    with args.output.open("xb") as out:
        out.write(r.j.guide.encode(records))
    print("Working copies only", len(records), r.j.digest(records))

    print("Review paths only", {key: len(values) for key, values in paths.items()})
