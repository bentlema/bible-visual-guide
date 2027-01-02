"""Compile the first Guide roster offline. No dispatch, provider or AWS credentials."""

import argparse
import json
import os
import re
import sys
from hashlib import sha256
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(Path(__file__).resolve().parent))
try:
    import joshua_intake
    from guide_admission import check, preview
finally:
    sys.path.pop(0)

ROSTER = "art-direction/character-registry/intake/kenaz-01.json"
ROSTER_SHA = "42df3c2a494a9922202244aa353b2c498160218291da6fcf2aef041f72aecbbc"
STYLE = (
    "Create a vertical head-and-shoulders watercolor on warm textured paper. "
    "Use rich transparent pigments, fine engraved pen lines and soft daylight. "
    "Keep the eyes detailed and the brushwork visible. No lettering, border, halo, "
    "modern objects or other figures."
)
FRONT_VIEW = (
    "At eye level, center the whole face straight toward the viewer. "
    "Keep the head upright, chin level and nose centered, with both cheeks and "
    "both eyes clearly visible. Both eyes look directly at the viewer with natural "
    "eye contact. Preserve individual asymmetry. Relax the shoulders. "
    "Override other expression cues. Choose exactly one restrained expression: a slight "
    "smirk, a subtle grin, a gentle smile, or a focused, intense look with a "
    "relaxed brow. Keep the mouth closed, lips lightly together, no visible teeth. "
    "Avoid broad smiles, laughter, anger, scowls and exaggerated expressions."
)


def encode(value):
    return json.dumps(
        value, ensure_ascii=False, sort_keys=True, separators=(",", ":"), allow_nan=False
    ).encode()


def read_roster(raw):
    check(sha256(raw).hexdigest() == ROSTER_SHA, "Unreviewed editorial roster")
    return json.loads(raw)


def select(roster, candidates):
    eligible = {c["identity"]: c for c in candidates}
    ids = [brief["identity"] for brief in roster]
    check(
        1 <= len(ids) <= 8 and len(set(ids)) == len(ids) and set(ids) <= eligible.keys(),
        "Expected one to eight distinct eligible first portraits",
    )
    return [(brief, eligible[brief["identity"]]) for brief in roster]


def family_direction(identity, version, cues):
    """Use reproducible artistic emphasis. A retry can never reshuffle the family."""
    parents = {r["role"]: r["trait"] for r in cues if r["role"] in ("father", "mother")}
    check(len(parents) == sum(c["role"] in ("father", "mother") for c in cues), "Ambiguous parents")
    if set(parents) == {"mother", "father"}:
        seed = sha256(f"family-v1/{identity}/{version}".encode()).digest()
        maternal = (35, 45, 50, 55, 65)[int.from_bytes(seed[:4], "big") % 5]
        weights = {"mother": maternal, "father": 100 - maternal}
        details = " and ".join(
            f"{n}% emphasis on the {role}’s {parents[role]}" for role, n in weights.items()
        )
        return f"As an artistic guide, give {details}. Keep an individual face.", weights
    traits = list(dict.fromkeys(c["trait"] for c in cues))
    if not traits:
        return "", {}
    return "Suggest the family resemblance subtly through " + " and ".join(traits) + ".", {}


def portrait_expression(text):
    """Correct incompatible mouth cues only in new reference drafts."""
    text = text.replace("His mouth is slightly open in mid-sentence.",
                        "His lips rest together as he listens.")
    text = text.replace("a faint gap between the front teeth in a natural smile",
                        "a gentle closed-mouth smile")
    text = text.replace("an irrepressible grin", "a subtle grin")
    text = text.replace("Let his parted lips suggest a measured answer.",
                        "Give him a focused look with relaxed, closed lips.")
    text = text.replace("calling out from mount Gerizim", "on mount Gerizim")
    text = text.replace("Part his lips naturally as if projecting his voice.",
                        "Keep his lips closed and his gaze focused.")
    text = text.replace("lips are parted in a quiet appeal", "lips are gently closed")
    text = text.replace("lips slightly parted in the quiet certainty of speech",
                        "lips gently closed in quiet confidence")
    text = text.replace("lips are parted to catch breath", "lips are gently closed")
    text = re.sub(r"\blips (?:just |slightly |softly |faintly )parted\b",
                  "lips gently closed", text, flags=re.I)
    text = re.sub(r"\b(?:(?:slightly|softly|faintly) )?parted lips\b",
                  "closed lips", text, flags=re.I)
    text = re.sub(r"\b(?:slightly )?open mouth\b", "closed mouth", text, flags=re.I)
    return re.sub(r"\b(?:broad|wide) smile\b(?! lines?\b)", "gentle smile", text, flags=re.I)


def front_subject(text):
    """Remove directional conflicts before applying the reference expression rule."""
    text = text.replace("Her lowered eyes are bright", "Her eyes are bright")
    text = text.replace("as she watches for a returning chariot", "as she awaits a returning chariot")
    text = text.replace("small dark eyes and slightly lifted chin", "small dark eyes and firm mouth")
    text = text.replace("from the side of mount Ephraim", "from the slopes of mount Ephraim")
    check(not re.search(
        r"\b(?:three[- ]quarters?|(?:lowered|downcast|averted) eyes|eyes (?:averted|lowered|downcast)"
        r"|(?:look(?:ing)?|gaze|glanc(?:e|ing)) (?:to the |toward the |slightly )?(?:left|right|down|away|past|beyond)"
        r"|(?:lifted|raised|lowered) chin|(?:face|head) (?:turned|tilted)|(?:in|near|left|right) profile)\b", text, re.IGNORECASE
    ), "Resolve conflicting portrait direction before drafting")
    return text


def request(brief, person, report, records, *, roster_sha, replay_frozen=False):
    """Only the sealed Kenaz and Judges releases retain their original poses."""
    key = person["identity"]
    book, pid = key.split("/")
    profile = records["person:" + pid]["occurrences"][book]["profile"]
    check(brief["reference"] == person["reference"] and profile["version"] == 1, "Profile mismatch")
    check(person["family_note"].strip() or person["family_cues"], "Missing continuity review")
    family, weights = family_direction(key, 1, person["family_cues"])
    subject = brief["subject_direction"]
    setting = brief["setting_direction"]
    if not replay_frozen:
        subject = portrait_expression(front_subject(subject))
        family = portrait_expression(front_subject(family))
        setting = portrait_expression(front_subject(setting))
    parts = [
        subject,
        family,
        setting,
        STYLE,
        brief["composition"] if replay_frozen else FRONT_VIEW,
    ]
    prompt = " ".join(p for p in parts if p)
    item = {
        "schema": 1,
        "project": "visual-bible",
        "kind": "portrait",
        "subject": pid + "-" + brief["stage_id"],
        "version": 1,
        "style": {"id": "visual-bible-watercolor-engraved-pen"},
        "prompt": prompt,
        "references": [],
        "metadata": {
            "person_id": pid,
            "book": book,
            "stage_id": brief["stage_id"],
            "name": person["name"],
            "reference": person["reference"],
            "profile_version": profile["version"],
            "profile_sha256": sha256(encode(profile)).hexdigest(),
            "appearance": subject if not replay_frozen and person["appearance"] == brief["subject_direction"] else person["appearance"],
            "scripture_sha256": joshua_intake.PCE_SHA,
            "history_sha256": report["history_sha256"],
            "intake_sha256": report["intake_sha256"],
            "roster_sha256": roster_sha,
            "family_cues": person["family_cues"],
            "family_note": person["family_note"],
            "artistic_weights": weights,
            "region": person["region"],
            "owner_likeness_required": True,
        },
    }
    if not replay_frozen:
        item["metadata"]["portrait_view"] = "front-direct-v1"
    return item


def prepare(history, root=ROOT):
    report = joshua_intake.inventory(history, root)
    existing = preview(history)
    roster = read_roster((root / ROSTER).read_bytes())
    # An occurrence in the continuation is not a newly admitted person.
    selected = select(roster, existing["candidates"])
    records = {r["id"]: r for r in json.loads(history)["records"]}
    requests = [
        request(brief, person, report, records, roster_sha=ROSTER_SHA, replay_frozen=True)
        for brief, person in selected
    ]
    return requests, report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("history", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    os.umask(0o077)
    try:
        requests, report = prepare(args.history.read_bytes())
        args.output.mkdir(mode=0o700, exist_ok=False)
        for name, body in (("inventory.json", report), ("requests.json", requests)):
            with (args.output / name).open("xb") as stream:
                stream.write(encode(body))
    except (OSError, KeyError, ValueError) as error:
        parser.error(str(error))
    print(
        f"Joshua 16–24 · {report['verses_reviewed']} verses · {len(report['reused'])} returning identities · {len(report['holds'])} open occurrences"
    )
    print(f"{report['total_chapters_reviewed']}/929 chapters · next {report['next_chapter']}")
    print("Draft only. Requests SHA-256", sha256(encode(requests)).hexdigest())


if __name__ == "__main__":
    main()
