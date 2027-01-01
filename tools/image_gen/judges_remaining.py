"""Draft Judges 04–09 in dependency order. The operator binds approved images later."""

import argparse
import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import judges_intake as j
from guide_admission import check

PINS = {
    4: "81cf041140b9fc079e09504e3076f1febb545da590bcdde8821e79a1311d691f",
    5: "c362bd730e7cac18e66128ea2a57a8a64112420b0b99a1dbcb7e1048f2e29deb",
    6: "bb8d60ca873bd779364aea9ae4883017d4c24d3456cae3cc89436397b26a4854",
    7: "bd93e3a75b454b58f44e33cbb18c3c4b60f68b3ebc90fad48c1b1319f48186dc",
    8: "fb16261e26c7ffe378d90e94144ec2e3aae845c85cd96ce50fa1d21b387e8f7b",
    9: "23801dcde08d8e00602eeb8a957bcb10f64a81b390c268ada037900886c94f96",
}
WAVES = ((4, 5, 6), (7, 8), (9,))
ROLES = ("father", "mother")
# Never submitted in the December 30 run. Jephthah must precede his daughter.
DEFERRED = (
    (
        "jephthah",
        "jether-firstborn-of-gideon",
        "abimelech-son-of-gideon",
        "jotham-son-of-jerubbaal",
        "tola-son-of-puah",
    ),
    ("daughter-of-jephthah",),
)


def sheets(root):
    return {
        n: j.read((root / j.DIR / f"judges-{n:02}-roster.json").read_bytes(), pin)
        for n, pin in PINS.items()
    }


def candidate(identity, report):
    pid = identity.removeprefix("judges/")
    check(
        identity == "judges/" + pid
        and pid in report["candidates"]
        and pid not in report["holds"],
        "Unknown or held identity " + identity,
    )
    return pid, report["candidates"][pid]


def family(brief, report, earlier):
    labels, traits = brief["parents"], brief["traits"]
    check(
        labels.keys() == traits.keys()
        and labels.keys() <= set(ROLES)
        and len(set(labels.values())) == len(labels),
        "Check parent roles and cues",
    )
    parents, cues = [], []
    for role in ROLES:
        if role not in labels:
            continue
        pid, parent = candidate(labels[role], report)
        check(
            pid in earlier
            and labels[role] != brief["identity"]
            and traits[role].strip(),
            "Missing earlier parent or trait for " + brief["identity"],
        )
        job = f"visual-bible/{pid}-{parent['stage_id']}/v001"
        parents.append({"role": role, "person_id": pid, "job": job})
        cues.append({"role": role, "trait": traits[role]})
    return parents, cues


def portrait(brief, report, earlier, roster_sha, *, replay_frozen=False):
    key = brief["identity"]
    pid, row = candidate(key, report)
    check(
        brief["stage_id"] == row["stage_id"]
        and row["stage_id"] in ("adult", "young-adult", "older-adult", "child", "youth")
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
    parents, cues = family(brief, report, earlier)
    person = {
        "identity": key,
        "name": row["name"],
        "reference": brief["reference"],
        "appearance": brief["subject_direction"],
        "region": brief["setting_direction"],
        "family_cues": cues,
        "family_note": row["note"],
    }
    profile = {"version": 1, "source": row, "art_direction": brief}
    records = {"person:" + pid: {"occurrences": {"judges": {"profile": profile}}}}
    item = j.guide.request(
        brief,
        person,
        report,
        records,
        roster_sha=roster_sha,
        replay_frozen=replay_frozen,
    )
    item["metadata"].update(
        parents=parents,
        review_policy="guide-likeness-v1",
        owner_likeness_required=False,
    )
    if parents:
        order = (
            "The first image shows the father and the second shows the mother."
            if len(parents) == 2
            else f"The only reference shows the {parents[0]['role']}."
        )
        direction = (
            "Use the references only for hints of kinship. Paint one distinct new face. "
            "Do not copy a parent's face, age, clothing or pose."
            if replay_frozen
            else "Use the family images only for the indicated traits. Paint one distinct "
            "person at the requested age. Set head position and gaze independently of the parents."
        )
        item["prompt"] = " ".join((order, direction, item["prompt"]))
    return item


def compile_waves(rosters, prior, report):
    earlier = {item["metadata"]["person_id"] for sheet in prior for item in sheet}
    check(
        list(map(len, prior)) == [8, 8, 8]
        and len(earlier) == 24
        and rosters.keys() == PINS.keys(),
        "Check Judges sheet boundaries",
    )
    waves = []
    for numbers in WAVES:
        new, wave = set(), []
        for number in numbers:
            roster = rosters[number]
            check(len(roster) == (7 if number == 9 else 8), "Check roster size")
            pin = j.digest(roster)
            items = []
            for brief in roster:
                item = portrait(brief, report, earlier, pin, replay_frozen=True)
                pid = item["metadata"]["person_id"]
                check(
                    pid not in earlier and pid not in new, "Duplicate identity " + pid
                )
                new.add(pid)
                items.append(item)
            wave.append(items)
        # Siblings may run concurrently, but every parent must precede the entire wave.
        earlier.update(new)
        waves.append(wave)
    check(
        len(earlier) == 71
        and earlier == report["candidates"].keys()
        and earlier.isdisjoint(report["holds"]),
        "Reconcile Judges coverage",
    )
    return waves


# Keep the sealed narrative directions intact for historical replay.
REFERENCE_EDITS = {
    "jephthah": ("One corner of the mouth tightens with a guarded question.",
                 "Give him a focused, intense look with relaxed brows and closed lips."),
    "jether-firstborn-of-gideon": ("Convey his hesitation through uncertain eyes and a lightly pressed mouth.",
                                   "Give him a gentle closed-mouth smile."),
    "abimelech-son-of-gideon": ("His lips purse slightly before he speaks.",
                                "Give him a slight closed-mouth smirk."),
    "jotham-son-of-jerubbaal": ("calling out from mount Gerizim. Give him a slender face, wavy dark brown hair lifted at one temple, light stubble, a fine high nose and a resolute expression. Part his lips naturally as if projecting his voice.",
                                 "on mount Gerizim. Give him a slender face, wavy dark brown hair lifted at one temple, light stubble, a fine high nose and a focused, intense look with closed lips."),
    "tola-son-of-puah": ("Let his expression convey patience as he listens.",
                          "Give him a gentle closed-mouth smile."),
    "daughter-of-jephthah": ("Her smile is spontaneous.",
                              "Give her a gentle closed-mouth smile."),
}


def reference_brief(source, pid):
    old, new = REFERENCE_EDITS[pid]
    text = source["subject_direction"]
    check(text.count(old) == 1, "Recheck the expression for " + pid)
    return dict(source, subject_direction=text.replace(old, new), composition=j.guide.FRONT_VIEW)


def deferred_drafts(rosters, report):
    """Prepare unbound drafts. Dependency order never proves a live parent approval."""
    source = {b["identity"]: b for sheet in rosters.values() for b in sheet}
    pending = {pid for group in DEFERRED for pid in group}
    earlier = report["candidates"].keys() - pending
    drafts = []
    for group in DEFERRED:
        roster = [
            reference_brief(source["judges/" + pid], pid)
            for pid in group
        ]
        pin = j.digest(roster)
        drafts.append([portrait(b, report, earlier, pin) for b in roster])
        earlier.update(group)
    return drafts


def prepare(history, root=j.ROOT, *, deferred=False):
    report = j.inventory(history, root)
    prior = j.compile_rosters(j.editorial(root)["rosters"], report)
    rosters = sheets(root)
    waves = compile_waves(rosters, prior, report)
    return deferred_drafts(rosters, report) if deferred else waves


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("history", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument(
        "--deferred",
        action="store_true",
        help="Draft only the six unsent frontal portraits in dependency order",
    )
    args = parser.parse_args()
    os.umask(0o077)
    try:
        waves = prepare(args.history.read_bytes(), deferred=args.deferred)
        filename = "deferred.json" if args.deferred else "waves.json"
        args.output.mkdir(mode=0o700)
        with (args.output / filename).open("xb") as stream:
            stream.write(j.guide.encode(waves))
        if args.deferred:
            print(
                "Draft only · 6 frontal portraits · verify parent approvals before release · SHA-256",
                j.digest(waves),
            )
        else:
            print(
                "Draft only · Judges 04–09 · 47 portraits · waves SHA-256",
                j.digest(waves),
            )
    except (OSError, KeyError, ValueError) as error:
        parser.error(str(error))


if __name__ == "__main__":
    main()
