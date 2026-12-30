"""Preview one frozen Visual Bible portrait or its ordered roster. No dispatch."""

import argparse
from functools import cache
import json
import os
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[2]
# Use the trusted checkout's validators. Never import code from the input snapshot.
sys.path.append(str(ROOT / "scripts"))
try:
    from new_book_portraits import blob
    from portrait_targets import PCE, PCE_SHA
    from series_policy import Packet, digest
    from series_protocol import SHA40, SHA64, SLUG, book, match, parse, require
finally:
    sys.path.pop()

MANIFEST = "production/portraits/active-s3.json"


def _reference(read, edge):
    """Match the frozen visual to the relative's exact decision and receipt."""
    visual = edge["visual"]
    key, scope = visual["person"], visual["packet"]
    registry, person = key.split("/")
    require(
        key in {edge["parent"], edge["child"]} and match(SLUG, person) and book(scope) == registry,
        "Wrong relative",
    )
    path = f"production/portraits/{scope}/receipts/{person}.json"
    raw = read(path)
    receipt = parse(raw)
    decisions = parse(read(f"production/portraits/keys/{scope}/owner-decisions.json"))
    (decision,) = [d for d in decisions["decisions"] if d["person_id"] == person]
    original = receipt["original"]
    require(
        receipt["person_id"] == person
        and decision["decision"] == "owner_approved_likeness"
        and decision["receipt"]["path"] == path
        and decision["receipt"]["sha256"] == digest(raw)
        and decision["original"] == original
        and original["backend"] == "s3"
        and original["version_id"] == visual["version_id"]
        and visual["version_id"]
        and visual["sha256"] == original["sha256"]
        and match(SHA64, visual["sha256"]),
        "Unverified family reference",
    )
    return {"use": "editorial-only", "visual": visual, "receipt": decision["receipt"]}


def _build(read, commit, scope, person_id):
    packet = Packet(scope, parse(read(MANIFEST)))
    release = packet.release(read)
    require(person_id in packet.PEOPLE, "Outside the frozen roster")
    prefix = f"docs/portrait-authorizations/{scope}"
    auth_raw, inputs_raw = read(prefix + ".json"), read(prefix + "-inputs.json")
    auth, inputs = parse(auth_raw), parse(inputs_raw)
    (rows,) = inputs["groups"]
    ids = list(packet.PEOPLE)
    require(
        auth["id"] == inputs["scope"] == scope
        and auth["stages"] == packet.STAGES
        and auth["source_commit"] == inputs["source_commit"]
        and match(SHA40, inputs["source_commit"])
        and auth["batch"] == [dict(book=packet.book, registry=packet.registry, ids=ids)]
        and auth["max_calls"] == 8
        and auth["per_person"] == 1
        and [r["person_id"] for r in rows] == ids,
        "Authorization or roster mismatch",
    )
    review = parse(read(packet.BASE + "/review.json"))
    plan = parse(read(packet.BASE + "/storage-plan.json"))
    for item in (review, plan):
        require(
            item["scope"] == scope
            and item["decision"] == "approved"
            and item["reviewer"]
            and item["authorization_blob"] == blob(auth_raw)
            and item["inputs_blob"] == blob(inputs_raw),
            "Invalid release review",
        )
    require(
        plan["creatives"] == {p: dict(stage_id=s, creative_version=1) for p, s in packet.STAGES.items()},
        "Storage plan mismatch",
    )

    i = ids.index(person_id)
    row = rows[i]
    registry_raw = read(packet.registry)
    registry = parse(registry_raw)
    person = registry["people"][person_id]
    source = registry["source"]
    require(
        source["path"] == PCE
        and source["sha256"] == PCE_SHA
        and row["registry"] == packet.registry
        and row["registry_blob"] == blob(registry_raw)
        and row["profile_pointer"] == f"/people/{person_id}/profile"
        and person["profile"]["version"] == 1
        and row["name"] == person["name"]
        and row["reference"] in person["anchors"],
        "Stale profile or Scripture pin",
    )
    # Do not recompile from a newer catalog or append style text to a frozen prompt.
    key = f"{packet.book}/{person_id}"
    note = inputs.get("continuity", {}).get(key)
    prompt = row["prompt"]
    require(
        note
        and prompt.strip()
        and note["prompt_sha256"] == digest(prompt.encode("utf-8"))
        and note["regional_evidence"]
        and note["review"]["individual"]
        and (note["links"] or note["review"]["family_note"].strip()),
        "Missing or stale continuity",
    )
    references = []
    for link in note["links"]:
        require(
            key in (link["child"], link["parent"])
            and link["trait"].strip()
            and link["reference"].strip(),
            "Invalid family cue",
        )
        if "visual" in link:
            references.append(_reference(read, link))

    stage = packet.STAGES[person_id]
    return {
        "schema": 1,
        "project": "visual-bible",
        "kind": "portrait",
        "subject": f"{person_id}-{stage}",
        "version": plan["creatives"][person_id]["creative_version"],
        "style": {"id": "visual-bible-watercolor-engraved-pen", "source": "frozen-prompt"},
        "prompt": prompt,
        "references": references,
        "metadata": {
            "preview_only": True,
            "render_authorized": False,
            "guide_commit": commit,
            "source_commit": inputs["source_commit"],
            "scope": scope,
            "release_sha256": packet.sha,
            "inputs_sha256": digest(inputs_raw),
            "book": packet.book,
            "person_id": person_id,
            "stage_id": stage,
            "registry": packet.registry,
            "registry_blob": row["registry_blob"],
            "profile_pointer": row["profile_pointer"],
            "identity": person,
            "scripture": source,
            "reference": row["reference"],
            "continuity": note,
            "prompt_sha256": note["prompt_sha256"],
            "prompt_bytes": len(prompt.encode("utf-8")),
            "sheet": {
                "ordinal": i + 1,
                "members": ids,
                "labels": [r["name"] for r in rows],
                "derived": release["derived"],
            },
            "owner_likeness_required": True,
            "reviewer": review["reviewer"],
        },
    }


def _snapshot(commit, root):
    """Read only committed blobs, never the working tree or the current branch."""
    require(match(SHA40, commit), "Supply a full guide commit SHA")

    def git(*args):
        return subprocess.check_output(
            ["git", "--no-replace-objects", *args],
            cwd=root,
            env={**os.environ, "GIT_NO_LAZY_FETCH": "1"},
        )

    require(git("cat-file", "-t", commit) == b"commit\n", "Expected a guide commit")

    @cache
    def read(path):
        require(
            path == PCE
            or (path.startswith("scripts/") and path.endswith(".py"))
            or path.endswith(".json"),
            "Unexpected release input",
        )
        return git("cat-file", "blob", f"{commit}:{path}")

    require(digest(read(PCE)) == PCE_SHA, "Changed Scripture")
    return read


def preview(commit, scope, person_id, *, root=ROOT):
    return _build(_snapshot(commit, root), commit, scope, person_id)


def preview_roster(commit, scope, *, root=ROOT):
    """Validate the whole packet before exposing any requests to the caller."""
    read = _snapshot(commit, root)
    packet = Packet(scope, parse(read(MANIFEST)))
    return {
        "schema": 1,
        "project": "visual-bible",
        "preview_only": True,
        "render_authorized": False,
        "guide_commit": commit,
        "scope": scope,
        "release_sha256": packet.sha,
        "requests": [_build(read, commit, scope, person) for person in packet.PEOPLE],
    }


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--commit", required=True)
    parser.add_argument("scope")
    selection = parser.add_mutually_exclusive_group(required=True)
    selection.add_argument("person_id", nargs="?")
    selection.add_argument("--roster", action="store_true", help="Preview all eight in sheet order")
    args = parser.parse_args(argv)
    try:
        if args.roster:
            result = preview_roster(args.commit, args.scope)
        else:
            result = preview(args.commit, args.scope, args.person_id)
        print(json.dumps(result, ensure_ascii=False, indent=2))
    except (ValueError, TypeError, KeyError, OSError, subprocess.CalledProcessError) as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    main()
