#!/usr/bin/env python3
"""Rebuild the issue 18 input manifest. This command cannot reserve or dispatch a call."""
import argparse
from collections import Counter
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
REG = Path("art-direction/character-registry")
GEN = REG / "genesis-v1.json"
EX = REG / "exodus-v1.json"
REC = Path("art-direction/reference-recovery/reconciliation.json")
PRIOR = Path("art-direction/character-priority/priority-reconciliation.json")
BASE = Path("production/portraits")
REVISIONS = ("seth", "enos")
# Additional identifiable human figures actually singled out in reviewed scene descriptions.
CAST = set("""abraham sarah lot hagar ishmael isaac rebekah jacob esau leah rachel laban
nimrod terah pharaoh-abram melchizedek bera lots-wife lots-elder-daughter lots-younger-daughter
abimelech-abraham ephron rebekahs-mother ahuzzath""".split())
STYLE = (
    "Paint one unlettered, vertical three-quarter head-and-shoulders reference portrait. "
    "Let the structure of the face, hairline and eye spacing carry the identity. "
    "Use traditional transparent watercolor on warm paper with fine engraved-pen strokes, "
    "rich natural pigments, luminous daylight and clear separation between lit and shaded planes. "
    "Keep skin tones natural, eyes and hands anatomically plausible, and the background quiet. "
    "Show only this person in the stated reference stage, wearing period-appropriate woven clothing. "
    "No narrative action, lettering, modern accessories, borders or halo."
)
# Existing authored designs remain authoritative. These additive choices are candidate
# prompt details where their source does not fully specify a face. They do not amend v1.
FINISH = {
    "abraham": "Angular lower cheeks, broad square chin, deep-set dark brown eyes, warm umber skin and sturdy shoulders. Silver threads show in dark wavy hair at the temples.",
    "sarah": "A long oval jaw tapering to a small rounded chin, a fine straight nose and warm olive-brown skin. Dark wavy hair gathered low beneath the shawl, with a few silver strands at the temples. Slim, upright frame.",
    "lot": "A long, slender face with narrow lower cheeks, dark slightly hooded eyes, an angled nose bridge and small pointed chin. Warm tan complexion, loose dark hair at the temples and a narrow frame.",
    "hagar": "Deep brown eyes beneath gently slanted brows, an open forehead, short broad nose and softly squared chin. Deep umber complexion, dark tightly waved hair at the edge of the cloth, a compact sturdy frame.",
    "ishmael": "Narrow youthful jaw, high cheeks, clear open forehead, slightly hooked nose, copper-brown skin, a long slim neck and unruly dark curls. Show an adolescent boy with no adult beard.",
    "isaac": "Slender oblong head with narrow chin and prominent nose, deep brown eyes set wide apart, warm brown complexion and dark wavy beard. Lean shoulders, quiet upright bearing.",
    "rebekah": "Wide cheeks, softly rounded chin, level dark eyes beneath long arched brows, straight nose and warm copper-brown skin. Dark plait drawn behind one ear; strong slender shoulders.",
    "jacob": "Long dark brows, an alert narrow-eyed gaze, long face with a subtle chin dimple and a fine, slightly ridged nose. Medium brown skin, dark side-parted waves, a short neat beard and lean shoulders.",
    "esau": "Broad cheek planes, wide-set amber-brown eyes and heavy brows, a strong blunt chin and broad nose. Sun-warmed tan skin, thick reddish-brown curls and full reddish beard, a deep upper chest.",
    "leah": "Soft brown eyes framed by a straight inner brow, broad smooth forehead, full rounded cheeks and an even jaw. Warm brown complexion, thick dark waves gathered low; broad, relaxed shoulders.",
    "rachel": "Narrower jaw than her sister, high cheeks, gently hooked nose, bright dark eyes under tapered brows and a small softly projecting chin. Golden-brown skin and a lean, balanced frame.",
    "laban": "Rebekah’s dark eyes echoed under heavier brows, an angular cheek ridge, narrow nose bridge, broad lower jaw. Medium olive-brown skin, dark waves streaked with grey at the hairline, sturdy shoulders."
}

def read(path):
    return json.loads((ROOT / path).read_bytes())

def digest(data):
    return hashlib.sha256(data).hexdigest()

def pin(path, data=None):
    data = (ROOT / path).read_bytes() if data is None else data
    return {"path": str(path), "bytes": len(data), "sha256": digest(data)}

def as_json(data):
    return (json.dumps(data, indent=2, ensure_ascii=False) + "\n").encode()

def field_sentence(label, value):
    return f"{label}: {value.rstrip('.')}."

def compile_inputs():
    genesis, exodus, recovery, revisions = (read(path) for path in [GEN, EX, REC, PRIOR])
    shared = {k for k, v in exodus["people"].items() if "profile_ref" in v}
    for k in shared:
        assert k in genesis["people"] and exodus["people"][k]["profile_ref"] == f"genesis-v1.json#/people/{k}"
    assert shared == exodus["people"].keys() & genesis["people"].keys()
    recovered = {member["character_id"] for batch in recovery["batches"] for member in batch["members"]}
    assert len(recovered) == 14 and not recovered.intersection(REVISIONS)
    revision_map = {row["character_id"]: row for row in revisions["proposed_revisions"]}
    assert set(revision_map) == set(REVISIONS)
    held, entries, files = [], [], {}
    for book, registry, book_path in [("Genesis", genesis, GEN), ("Exodus", exodus, EX)]:
        for person, record in registry["people"].items():
            if book == "Exodus" and person in shared:
                continue
            reference = ("Genesis " + record["anchor"]) if book == "Genesis" else record["anchors"][0]
            name = record["name"]
            row = {"person_id": person, "name": name, "book": book, "reference": reference}
            if person in recovered:
                held.append({**row, "reason": "existing-revised-individual"})
                continue
            classification = record.get("classification", "individual")
            if classification != "individual" or "identity_hold" in record:
                held.append({**row, "reason": record.get("identity_hold") or classification})
                continue
            source = record.get("profile_pin")
            if source:
                profile = Path(source["path"])
                profile_bytes = pin(profile)
                assert source["sha256"] == profile_bytes["sha256"]
                profile_data = read(profile)
                assert profile_data["character_id"] == person
                version = profile_data["version"]
                json_pointer = ""
            else:
                profile = book_path
                profile_bytes = pin(profile)
                profile_data = record.get("profile_v1", record.get("profile"))
                version = profile_data.get("version", 1)
                member = "profile_v1" if book == "Genesis" else "profile"
                json_pointer = f"/people/{person}/{member}"
            if person in revision_map:
                rev = revision_map[person]
                prompt = Path(rev["prompt"])
                prompt_pin = pin(prompt)
                assert rev["prompt_sha256"] == prompt_pin["sha256"] and rev["profile"] == str(profile)
                stage = rev["stage"]
                reason = "requested-revision"
            else:
                reason = "missing-first-candidate"
                role = record.get("identity", record.get("relationships"))
                description = [f"{name}. Identity in {reference}: {role.rstrip('.')}.",
                               "Physical details below are proposed artistic choices unless the passage states them."]
                if source:
                    wanted = {"ishmael": "adolescent", "isaac": "adult"}.get(person)
                    stages = profile_data["life_stages"]
                    selected = next(x for x in stages if x["id"] == wanted) if wanted else stages[0]
                    stage = selected["id"]
                    description += [selected["visual_stage"], profile_data["appearance"]["design"], FINISH[person]]
                elif book == "Genesis":
                    stage = profile_data["reference_stage"]
                    description.append(stage)
                    for field in ["face", "eyes", "nose", "hair", "complexion", "build", "garment"]:
                        description.append(field_sentence(field.capitalize(), profile_data[field]))
                    if profile_data.get("family_cue"):
                        description.append(profile_data["family_cue"])
                else:
                    a = profile_data["appearance"]
                    stage = a["apparent_stage_and_build"]
                    for field, value in a.items():
                        description.append(field_sentence(field.replace("_", " ").capitalize(), value))
                description.append(STYLE)
                data = " ".join(description).encode()
                assert data.endswith(b".") and not data.endswith(b"\n")
                prompt = BASE / "prompts" / f"{person}-v1.txt"
                files[prompt] = data
                prompt_pin = pin(prompt, data)
            priority = "requested-revision" if person in REVISIONS else "finite-100-cast" if person in CAST else "book-order"
            entries.append({**row, "reason": reason, "priority": priority, "profile": profile_bytes,
                            "profile_version": version, "profile_pointer": json_pointer,
                            "profile_record_sha256": digest(json.dumps(profile_data, sort_keys=True, ensure_ascii=False, separators=(",", ":")).encode()),
                            "stage": stage, "prompt": prompt_pin})
    def order(e):
        if e["person_id"] in REVISIONS:
            return (0, REVISIONS.index(e["person_id"]), 0, 0)
        passage = e["reference"].split()[1].split("-")[0]
        chapter, verse = map(int, passage.split(":"))
        return (1 if e["person_id"] in CAST else 2, int(e["book"] == "Exodus"), chapter, verse)
    entries.sort(key=order)
    manifest = {"schema_version": 1, "kind": "issue-18-reference-portraits",
                "authority": "Candidate input compilation. A worker needs reviewed inputs, a prepared ledger and a verified published assignment.",
                "source_registry": [pin(p) for p in (GEN, EX, REC, PRIOR, REG / "cast-audit.md")],
                "total": len(entries), "entries": entries}
    assert len({e["person_id"] for e in entries}) == len({e["prompt"]["sha256"] for e in entries}) == len(entries)
    assert len(held) + len(entries) == len(set(genesis["people"]) | set(exodus["people"]))
    files[BASE / "manifest.json"] = as_json(manifest)
    files[BASE / "exclusions.json"] = as_json({"schema_version": 1, "shared_genesis_ids_in_exodus": sorted(shared), "excluded_records": held})
    return files, manifest, held, shared

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="Compare every calculated output with the saved bytes.")
    args = parser.parse_args()
    files, manifest, held, shared = compile_inputs()
    for path, data in files.items():
        out = ROOT / path
        if args.check:
            if out.read_bytes() != data:
                raise SystemExit(f"Stale output: {path}")
        else:
            out.parent.mkdir(parents=True, exist_ok=True)
            out.write_bytes(data)
    print(f"{manifest['total']} candidates, {len(held)} excluded records and {len(shared)} cross-book identities")
    print(dict(Counter(row["book"] for row in manifest["entries"])))
