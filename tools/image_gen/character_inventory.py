"""Build the private, read-only character image inventory from a full Guide checkout."""

import argparse
import json
import os
import re
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(Path(__file__).resolve().parent))
import guide_history as history
import guide_intake as guide
import inventory_view
import revision_sync
import judges_intake as judges
import judges_remaining as family
import portrait_evidence as evidence
import ruth_intake as ruth
import samuel_intake as samuel
from guide_admission import REVIEWED, check
from legacy_pose import classify_pose, frontal_text

AS_OF = "2026-12-31T01:52:36Z"
RUTH_SHA = "7991c4bf73a5edadffa44e941382453e98a54bca0fcf34fee02a4325726b14f2"
NOTES_SHA = "19303e862a338461497e04fb6886d991b5cc44b47c845130ab1bed1a4ab18e6c"
# Observed results at the checkpoint. No approval or grant can be issued by this tool.
ESCALATIONS = {
    "samson",
    "sisera",
    "mother-of-jephthah",
    "young-man-of-succoth",
    "gideon-son-of-joash",
    "puah-son-of-dodo",
    "timnite-wife-of-samson",
    "son-of-micah-consecrated-as-priest",
    "concubine-from-bethlehemjudah",
}
PROVENANCE = {
    "receipt": "Saved request text matches the worker receipt.",
    "charge": "Charged prompt matches the recorded receipt.",
    "reported": "Owner-reported text. Exact dispatch unconfirmed.",
    "draft": "Source draft only. Exact dispatch unavailable.",
    "frozen": "Frozen Guide request matched to the operator report.",
}


def asset_id(person, stage, slot, revision):
    """A new stage or view starts its own revision series."""
    check(type(revision) is int and 1 <= revision <= 999, "Invalid revision")
    parts = person.split("/")
    check(
        len(parts) == 2
        and all(
            re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", x) for x in (*parts, stage, slot)
        ),
        "Invalid asset identity",
    )
    return f"{person}/portraits/{stage}/{slot}/v{revision:03d}"


def character(key, name, state, aliases=(), reason=None):
    return {
        "id": key,
        "name": name,
        "aliases": sorted(set(aliases)),
        "state": state,
        "reason": reason,
        "portraits": [],
        "frontal": None,
    }


def add_version(
    person,
    stage,
    revision,
    decision,
    source_id,
    raw,
    kind,
    view,
    description,
    *,
    slot="primary",
    sha=None,
    observation=None,
):
    key = asset_id(person["id"], stage, slot, revision)
    check(
        raw.strip()
        and description.strip()
        and not any(row["asset_id"] == key for row in person["portraits"]),
        "Incomplete or duplicate version",
    )
    entry = {
        "asset_id": key,
        "stage": stage,
        "slot": slot,
        "version": f"v{revision:03d}",
        "decision": decision,
        "source_id": source_id,
        "prompt": raw,
        "prompt_sha256": history.digest(raw.encode()),
        "evidence": kind,
        "provenance": PROVENANCE[kind],
        "view": view,
        "description": description,
        "sha256": sha,
        "observation": observation,
        "angle": None,
        "gaze": None,
        "observation_source": "Historical recovery record" if observation else None,
    }
    person["portraits"].append(entry)
    return entry


def proposal(
    person, stage, ref, prompt, note, *, based_on=None, parents=None, weights=None
):
    check(
        person["state"] not in {"held", "age-pending"} and person["frontal"] is None,
        "Unexpected draft for " + person["id"],
    )
    check(
        prompt.endswith(guide.FRONT_VIEW) and prompt.count(guide.FRONT_VIEW) == 1,
        "Missing or repeated frontal instruction",
    )
    prompt = guide.portrait_expression(prompt)
    check(guide.front_subject(prompt) == prompt, "Resolve competing gaze")
    if based_on:
        prompt = (
            "Preserve the identity, age and distinctive features of the person in the approved reference image. "
            + prompt
        )
    person["frontal"] = {
        "stage": stage,
        "reference": ref,
        "based_on": based_on,
        "note": note,
        "view": "frontal",
        "gaze": "direct",
        "camera": "eye level",
        "framing": "head and shoulders",
        "prompt": prompt,
        "prompt_sha256": history.digest(prompt.encode()),
        "parents": parents or {},
        "artistic_weights": weights or {},
    }


def imported(root, source, rows):
    by_id = {r["id"]: r for r in rows}
    materials, unused = evidence.resolve(root, source, rows, guide.FRONT_VIEW)
    result = {}
    for row in rows:
        if row["kind"] != "person":
            continue
        pid = row["id"].removeprefix("person:")
        book = row["origin"]
        entry = row["occurrences"][book]
        hold = row["identity_hold"]
        aliases = [a for occ in row["occurrences"].values() for a in occ["aliases"]]
        state = (
            "held" if hold else "approved" if row["approved_version"] else "deferred"
        )
        person = character(
            book + "/" + pid,
            entry["name"],
            state,
            aliases,
            hold["reason"].replace("_", " ") if hold else None,
        )
        result[person["id"]] = person
        for uid in sorted(row["versions"]):
            v = by_id[uid]
            kind, path, text, observed, anchor = materials[uid]
            stage = v["stage_id"]
            record = add_version(
                person,
                stage,
                v["creative_version"],
                v["state"],
                uid,
                text,
                kind,
                classify_pose(text),
                evidence.legacy_description(text, stage, entry["name"]),
                sha=v["original"]["sha256"],
                observation=observed,
            )
            record["prompt_source"] = path
            record["authority"] = "Imported history"
            if uid == row["approved_version"] and not hold:
                ref = anchor or (
                    entry["anchors"][0]
                    if "anchors" in entry
                    else book.title() + " " + entry["anchor"]
                )
                cleaned = frontal_text(text)
                note = "Check the actual angle and gaze first. Use the approved likeness as the reference for any separate view."
                if kind == "draft":
                    note = (
                        "Early draft. Reconcile the design with the approved painting before reuse. "
                        + note
                    )
                    cleaned = cleaned.replace(
                        "restrained earth pigments", "rich natural earth pigments"
                    )
                    if pid == "adam":
                        cleaned = cleaned.replace(
                            "visually about 30–35",
                            "visibly older as in the approved painting",
                        )
                        cleaned = cleaned.replace(
                            "Thick dark chestnut-brown hair",
                            "Dark hair streaked with grey",
                        )
                        cleaned = cleaned.replace(
                            "short full chestnut beard", "full grey beard"
                        )
                proposal(
                    person,
                    stage,
                    ref,
                    cleaned + " " + guide.FRONT_VIEW,
                    note,
                    based_on=record["asset_id"],
                )
    return result, unused


def draft_ruth(root, report, people):
    briefs = judges.read(
        (root / judges.DIR / "ruth-portraits.json").read_bytes(), RUTH_SHA
    )
    check(briefs.keys() == report["candidates"].keys(), "Incomplete Ruth set")
    relations = {
        p["child"]: {role: p[role] for role in family.ROLES if role in p}
        for p in report["parentage"]
    }
    for pid, b in briefs.items():
        identity = "ruth/" + pid
        row = report["candidates"][pid]
        aliases = [a for a, r in report["aliases"].items() if r["identity"] == identity]
        check(
            identity not in people
            and b["stage_id"] == row["stage_id"]
            and b["reference"] in {"Ruth " + r for r in row["anchors"]}
            and b["parents"] == relations.get(identity, {}),
            "Changed Ruth subject or parents",
        )
        if b["stage_id"] == "genealogy-only":
            check(
                pid == "david"
                and not b["subject_direction"]
                and not b["setting_direction"],
                "Choose age from Samuel before portrait drafting",
            )
            people[identity] = character(
                identity, row["name"], "age-pending", aliases, row["note"]
            )
            continue
        person = character(identity, row["name"], "draft", aliases)
        people[identity] = person
        check(
            b["traits"].keys() == b["parents"].keys()
            and b["subject_direction"].strip()
            and b["setting_direction"].strip(),
            "Check Ruth cues",
        )
        cues = [
            {"role": role, "trait": b["traits"][role]}
            for role in family.ROLES
            if role in b["traits"]
        ]
        traits, weights = guide.family_direction(identity, 1, cues)
        parts = [
            b["subject_direction"],
            traits,
            b["setting_direction"],
            guide.STYLE,
            guide.FRONT_VIEW,
        ]
        note = "Editorial draft only. Check the identity and holds before planning."
        if cues:
            note = (
                "Bind approved and age-appropriate family references before a release."
            )
        if pid == "jesse-father-of-david":
            note = "Wait for a suitable Obed reference. His current brief depicts an infant."
        proposal(
            person,
            b["stage_id"],
            b["reference"],
            " ".join(filter(None, parts)),
            note,
            parents=b["parents"],
            weights=weights,
        )
    for identity in briefs:
        for parent in briefs[identity]["parents"].values():
            check(
                parent in people and people[parent]["state"] in {"approved", "draft"},
                "Missing or held parent " + parent,
            )


def guide_portraits(root, raw, people):
    kenaz, continuation = guide.prepare(raw, root)
    report = judges.inventory(raw, root)
    initial = judges.editorial(root)["rosters"]
    first = judges.compile_rosters(initial, report)
    sheets = family.sheets(root)
    waves = family.compile_waves(sheets, first, report)
    check(
        judges.digest(kenaz)
        == "541b53f7f5e8ace86814c1f362bb79c9aae9595b1c4ef5523b1bfda6471c2504"
        and judges.digest(first)
        == "15bb0061d2dc5a01157adedda61eab040621d0cfb66b3ba4d4702f7e9595ed30"
        and judges.digest(waves)
        == "1695678eb2691d8918311266ca74decda2cd480130455f0010ac6f7315b1a01a",
        "Unexpected frozen requests",
    )
    skipped = {pid for group in family.DEFERRED for pid in group}
    originals = [kenaz, *first, *(s for wave in waves for s in wave)]
    rosters = [
        guide.read_roster((root / guide.ROSTER).read_bytes()),
        *initial,
        *sheets.values(),
    ]
    for number, (sheet, roster) in enumerate(zip(originals, rosters, strict=True)):
        for item, b in zip(sheet, roster, strict=True):
            meta = item["metadata"]
            pid = meta["person_id"]
            identity = meta["book"] + "/" + pid
            check(identity == b["identity"], "Wrong roster order")
            if number:
                check(identity not in people, "Cross-book duplicate")
                person = character(identity, meta["name"], "deferred")
                people[identity] = person
            else:
                person = people[identity]
                check(
                    person["state"] == "deferred" and not person["portraits"],
                    "Check Kenaz",
                )
            stage = meta["stage_id"]
            based_on = None
            if pid not in skipped:
                state = "escalated" if pid in ESCALATIONS else "approved"
                person["state"] = state
                v = add_version(
                    person,
                    stage,
                    1,
                    state,
                    "visual-bible/" + item["subject"] + "/v001",
                    item["prompt"],
                    "frozen",
                    b["composition"],
                    b["subject_direction"] + " " + b["setting_direction"],
                )
                v["authority"] = "Owner" if number <= 3 else "Delegated reviewer"
                v["sheet"] = f"Judges {number:02d}" if number else "Kenaz"
                based_on = v["asset_id"]
            else:
                person["superseded_draft"] = item["prompt"]
            if number >= 4:
                current = family.portrait(
                    b, report, report["candidates"].keys(), meta["roster_sha256"]
                )
                prompt = current["prompt"]
                if based_on and b.get("parents"):
                    # A new view must preserve the existing face, even with ancestral trait cues.
                    marker = "Set head position and gaze independently of the parents. "
                    check(prompt.count(marker) == 1, "Unexpected family instructions")
                    prompt = prompt.split(marker)[1]
            else:
                base = item["prompt"].removesuffix(b["composition"])
                check(base != item["prompt"], "Unexpected original composition")
                prompt = guide.front_subject(base) + guide.FRONT_VIEW
            note = "Check the actual angle and gaze. For a new view, use this person's approved painting as the reference."
            if pid in ESCALATIONS:
                note = "Owner decision pending. Do not use this version as a reference until approved."
            if pid in skipped:
                note = "Deferred. Require live parent approvals, current holds check and a new grant."
            proposal(
                person,
                stage,
                meta["reference"],
                prompt,
                note,
                based_on=based_on,
                parents=b.get("parents"),
                weights=meta["artistic_weights"],
            )
    drafts = family.deferred_drafts(sheets, report)
    for group in drafts:
        for item in group:
            person = people["judges/" + item["metadata"]["person_id"]]
            check(
                person["state"] == "deferred"
                and person["frontal"]["prompt"] == item["prompt"],
                "Deferred portrait does not match the new brief",
            )
    return continuation, report


def attach_notes(rows, notes):
    """Optional private observations never change a decision or admit an image."""
    check(judges.digest(notes) == NOTES_SHA, "Unrecognized observation supplement")
    by_job = {
        v["source_id"]: v
        for row in rows
        for v in row["portraits"]
        if v["evidence"] == "frozen"
    }
    check(notes.keys() <= by_job.keys(), "Unmatched observation")
    for job, n in notes.items():
        v = by_job[job]
        if n["sha256"]:
            text = f"{n['angle'].capitalize()}. Gaze {n['gaze']}. " + n["observation"]
            source = "Visual inspection of the digest-matched comparison original"
        else:
            text = n["observation"]
            source = (
                "Reviewer report for this job. Original not independently matched here."
            )
        v.update(
            observation=text,
            observation_source=source,
            angle=n["angle"],
            gaze=n["gaze"],
            sha256=n["sha256"],
        )


def samuel_brief(person, study, relation):
    """Separate the editorial age and traits from the identity evidence."""
    identity = person["id"]
    parents = {role: relation[role] for role in family.ROLES if role in relation}
    cues = [{"role": role, "trait": relation["traits"][role]} for role in parents]
    traits, weights = guide.family_direction(identity, 1, cues)
    note = "Editorial proposal. Verify the current identity and holds before use."
    if parents:
        note = "Wait for approved, age-appropriate family references. Verify each exact version before use."
    stage = study["stage_id"]
    ref = study.get("portrait_anchor", study["anchors"][0])
    life = {
        "youth": "a youth",
        "infant": "an infant",
        "child": "a child",
        "young-adult": "a young adult",
        "adult": "an adult",
        "older-adult": "an older adult",
    }[stage]
    subject = f"Paint a single likeness of {person['name']} as {life}."
    if "after" in study:
        subject += " Preserve the distinctive identity of the same person in the earlier approved portrait."
    parts = [
        subject,
        study["appearance"],
        traits,
        "Keep a quiet wash of warm stone and pale earth behind the figure.",
        guide.STYLE,
        guide.FRONT_VIEW,
    ]
    proposal(
        person,
        stage,
        "1 Samuel " + ref,
        " ".join(filter(None, parts)),
        note,
        parents=parents,
        weights=weights,
    )
    brief = person["frontal"]
    brief["reference_stages"] = dict(relation.get("reference_stages", {}))
    brief["editorial_note"] = study["note"]


def draft_samuel(report, people):
    """Join later anchors by identity. Keep held occurrences out of the portrait list."""
    relations = {r["child"]: r for r in report["parentage"]}
    for key, study in report["candidates"].items():
        identity = "1-samuel/" + key
        check(identity not in people, "Duplicate Samuel candidate")
        people[identity] = character(identity, study["name"], "draft")
    for key, rows in report["reused"].items():
        people[key]["samuel_occurrences"] = rows
    for row in report["aliases"].values():
        aliases = people[row["identity"]]["aliases"]
        if row["wording"] not in aliases:
            aliases.append(row["wording"])
            aliases.sort()
    david = report["david"]
    person = people[david["identity"]]
    check(
        person["state"] == "age-pending" and not person["portraits"],
        "Reconcile David's age",
    )
    person.update(state="draft", reason=None)
    studies = {"1-samuel/" + key: value for key, value in report["candidates"].items()}
    studies[david["identity"]] = david
    for identity, study in studies.items():
        person = people[identity]
        samuel_brief(person, study, relations.get(identity, {}))
        if identity in report["family_questions"]:
            question = report["family_questions"][identity]
            person["frontal"]["family_question"] = question
            person["frontal"]["note"] = (
                "Resolve the family question before release. "
                + report["holds"][question]["reason"]
            )

    for study in report["later_studies"]:
        person = people[study["identity"]]
        # The next age is a separate slot. Its immediate predecessor is a proposal,
        # so a reference to an existing painted version would be misleading.
        drafts = [person["frontal"], *person.get("later_frontal", [])]
        check(drafts[-1]["stage"] == study["after"], "Missing continuity stage")
        stage = character(person["id"], person["name"], "draft")
        samuel_brief(stage, study, {})
        later = stage["frontal"]
        later["after_stage"] = study["after"]
        later["note"] = (
            "Wait for the approved "
            + study["after"].replace("-", " ")
            + " likeness of this same person. Keep the earlier study."
        )
        person.setdefault("later_frontal", []).append(later)

    for identity in studies:
        brief = people[identity]["frontal"]
        for role, key in brief["parents"].items():
            parent = people[key]
            check(
                parent["state"] in {"approved", "draft"},
                "Missing or held family reference",
            )
            stages = [parent["frontal"], *parent.get("later_frontal", [])]
            required = brief["reference_stages"].get(role, stages[0]["stage"])
            check(
                required in {s["stage"] for s in stages}
                and required not in {"child", "infant"},
                "Choose a suitable family reference before planning",
            )
            brief["reference_stages"][role] = required


def compile_catalog(root, notes=None):
    src = history.Source(root)
    sealed = history.compile_history(src)
    raw = history.encode(sealed)
    check(history.digest(raw) == REVIEWED, "Wrong paused snapshot")
    people, unused = imported(root, src, sealed["records"])
    joshua, judges_report = guide_portraits(root, raw, people)
    ruth_report = ruth.inventory(raw, root)
    draft_ruth(root, ruth_report, people)
    samuel_report = samuel.inventory(raw, root)
    draft_samuel(samuel_report, people)
    unresolved = [
        {"book": r["book"], "key": k, **v}
        for r in (joshua, judges_report, ruth_report, samuel_report)
        for k, v in r["holds"].items()
    ]
    rows = list(people.values())
    if notes is not None:
        attach_notes(rows, notes)
    check(
        Counter(p["state"] for p in rows)
        == {
            "approved": 611,
            "held": 35,
            "deferred": 6,
            "escalated": 9,
            "draft": 96,
        },
        "Reconcile the dated inventory against the next production readback",
    )
    revision_sync.apply(rows)
    return {
        "schema_version": 1,
        "as_of": AS_OF,
        "approval_source": "verified-s3" if "GUIDE_INVENTORY_AWS_ACCOUNT" in os.environ else "offline",
        "history_sha256": REVIEWED,
        "render_authorized": False,
        "publication_authorized": False,
        "characters": rows,
        "open_occurrences": unresolved,
        "unused_proposals": unused,
        "observations": notes,
        "through_book": "1 Samuel",
        "chapters_reviewed": samuel_report["total_chapters_reviewed"],
        "next_chapter": samuel_report["next_chapter"],
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "output", type=Path, help="New private directory outside the checkout"
    )
    parser.add_argument(
        "--observations",
        type=Path,
        help="An earlier inventory export containing the private supplement",
    )
    args = parser.parse_args()
    os.umask(0o077)
    try:
        check(
            not args.output.resolve().is_relative_to(ROOT),
            "Choose a private directory outside Git",
        )
        notes = (
            json.loads(args.observations.read_bytes())["observations"]
            if args.observations
            else None
        )
        catalog = compile_catalog(ROOT, notes)
        raw = guide.encode(catalog)
        page = inventory_view.html(catalog)
        args.output.mkdir(mode=0o700)
        for name, body in (("json", raw), ("html", page.encode())):
            with (args.output / ("Character-Image-Inventory." + name)).open(
                "xb"
            ) as out:
                out.write(body)
        rows = catalog["characters"]
        print(
            "Characters",
            len(rows),
            "versions",
            sum(len(p["portraits"]) + len(p.get("approved_revisions", [])) for p in rows),
            "frontal drafts",
            sum(bool(p["frontal"]) for p in rows),
            "additional ages",
            sum(len(p.get("later_frontal", [])) for p in rows),
            "SHA-256",
            history.digest(raw),
        )
        print("Read-only export. No release or decision.")
    except (KeyError, OSError, ValueError) as e:
        parser.error(str(e))


if __name__ == "__main__":
    main()
