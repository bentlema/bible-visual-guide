#!/usr/bin/env python3
"""Read-only queries and validation for versioned visual art direction."""
import argparse
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

def read_json(path):
    return json.loads(path.read_text(encoding="utf-8"))

def repo_path(root, path):
    candidate = (root / path).resolve()
    if not candidate.is_relative_to(root.resolve()):
        raise ValueError(f"Outside repository: {path}")
    return candidate

def latest_scenes(root):
    groups = {}
    for path in sorted((root / "art-direction" / "scenes").glob("*/v*.json")):
        scene = read_json(path)
        sid, version = scene["scene_id"], scene["version"]
        if sid != path.parent.name or path.stem != f"v{version}" or not isinstance(version, int) or version < 1:
            raise ValueError(f"Scene ID/version mismatch: {path}")
        previous = groups.get(sid)
        if previous is None or version > previous["version"]:
            groups[sid] = scene
    return sorted(groups.values(), key=lambda scene: scene["scene_id"])

def impact(root, kind, identifier):
    """Return the latest indexed scenes, never authorize regeneration."""
    def matches(scene):
        if kind == "character":
            return any(c["character_id"] == identifier for c in scene.get("cast", []))
        if kind == "subject":
            return any(s["subject_id"] == identifier for s in scene.get("subjects", []))
        return read_json(repo_path(root, scene["style_profile"]))["style_id"] == identifier
    scenes = latest_scenes(root)
    observed = []
    if kind == "character":
        for path in sorted((root / "art-direction/outputs").glob("*/*.json")):
            output = read_json(path)
            if any(c["character_id"] == identifier for c in output.get("observed_cast") or []):
                observed.append({"scene_id": output["scene_id"], "attempt_id": output["attempt_id"],
                                 "record": path.relative_to(root).as_posix()})
    return {"observed_character_outputs": observed, "kind": kind, "identifier": identifier, "indexed_scene_count": len(scenes),
            "coverage": "indexed scenes only; unindexed inherited artwork may also be affected",
            "affected": [{"scene_id": s["scene_id"], "passage": s["passage"],
                          "version": s["version"], "production_sequence": s.get("production_sequence")}
                         for s in scenes if matches(s)]}

def check_fingerprint(root, entry, *, check_size=True):
    data = repo_path(root, entry["path"]).read_bytes()
    if (check_size and len(data) != entry["bytes"]) or hashlib.sha256(data).hexdigest() != entry["sha256"]:
        raise ValueError(f"Fingerprint mismatch: {entry['path']}")

def check_profile(root, path, id_key, identifier=None):
    p = repo_path(root, path)
    record = read_json(p)
    if record["schema_version"] != 1 or p.stem != f"v{record['version']}" or record[id_key] != p.parent.name:
        raise ValueError(f"Invalid pinned profile: {path}")
    if identifier is not None and record[id_key] != identifier:
        raise ValueError(f"Profile identity mismatch: {path}")
    return record

def preview(root, scene_id, version=None):
    """Assemble an editable draft using only the selected scene and its pins."""
    candidates = [s for s in latest_scenes(root) if s["scene_id"] == scene_id]
    if not candidates:
        raise ValueError(f"Unknown indexed scene: {scene_id}")
    scene = candidates[0]
    if version is not None:
        scene = read_json(root / "art-direction/scenes" / scene_id / f"v{version}.json")
    style = check_profile(root, scene["style_profile"], "style_id")
    lines = [f"Proposed text-only draft | {scene_id} v{scene['version']}",
             scene["pictured_moment"], f"Scriptural context: {scene['biblical_facts']}",
             f"Artistic staging: {scene['artistic_staging']}"]
    for cast in scene["cast"]:
        profile = check_profile(root, cast["profile"], "character_id", cast["character_id"])
        stages = {stage["id"]: stage for stage in profile["life_stages"]}
        stage = stages[cast["life_stage"]] if cast["life_stage"] is not None else {}
        appearance = {**profile["appearance"], **stage.get("appearance", {}),
                      **cast.get("appearance_overrides", {})}
        lines.append(f"{profile['name']} ({cast['profile']}): {cast['action']}.")
        age = cast.get("chronological_age_years") or stage.get("chronological_age_years")
        lines.append("Chronological context: " + (json.dumps(age, ensure_ascii=False) if age else "unknown"))
        if stage.get("source_refs"):
            lines.append("Age sources: " + ", ".join(stage["source_refs"]))
        apparent = cast.get("apparent_age_years", stage.get("apparent_age_years"))
        lines.append(f"Visual stage (artistic): {stage.get('visual_stage', 'unspecified')}. "
                     f"Apparent years: {apparent if apparent is not None else 'unspecified'}.")
        lines.extend(f"{key}: {value}" for key, value in appearance.items())
    for subject in scene.get("subjects", []):
        profile = check_profile(root, subject["profile"], "subject_id", subject["subject_id"])
        lines.extend([f"{profile['name']} ({subject['profile']}, artistic design): {profile['visual_design']}",
                      "Subject exclusions: " + ", ".join(profile["exclusions"])])
    lines.extend([f"Collection style ({scene['style_profile']}): {style['medium']} on {style['surface']}.",
                  "Palette: " + ", ".join(style["palette"]),
                  f"Collection composition and light: {style['composition']}. {style['light']}."])
    for key in ("setting", "composition", "lighting", "mood"):
        lines.append(f"Scene {key}: {scene[key]}")
    lines.append("Exclude: " + ", ".join(dict.fromkeys(style["exclusions"] + scene["exclusions"])))
    return "\n".join(lines)


def validate(root):
    """Validate present records; unknown observations and unindexed art are allowed."""
    scenes = latest_scenes(root)
    pending = 0
    for path in sorted((root / "art-direction" / "scenes").glob("*/v*.json")):
        s = read_json(path)
        if s["schema_version"] != 1 or not s["intended_description"].strip():
            raise ValueError(f"Invalid scene: {path}")
        check_profile(root, s["style_profile"], "style_id")
        for cast in s["cast"]:
            profile = check_profile(root, cast["profile"], "character_id", cast["character_id"])
            if cast["life_stage"] is not None and cast["life_stage"] not in {x["id"] for x in profile["life_stages"]}:
                raise ValueError(f"Unknown life stage: {path}")
        for subject in s.get("subjects", []):
            check_profile(root, subject["profile"], "subject_id", subject["subject_id"])
        check_fingerprint(root, s["scripture_source"], check_size=False)
        if s.get("status") == "authored_for_independent_review":
            if s.get("editorial_attestation") or s.get("output_record"):
                raise ValueError(f"Author input cannot attest review or output: {path}")
            prompt_evidence = [s["candidate_prompt"], *s["profile_fingerprints"]]
        else:
            prompt_evidence = [s["exact_approved_prompt"], s["editorial_attestation"]]
        for entry in [s["source_brief"], *prompt_evidence, *s.get("editorial_references", [])]:
            check_fingerprint(root, entry)
        if s.get("output_record"):
            out = read_json(repo_path(root, s["output_record"]))
            if out["scene_id"] != s["scene_id"] or out["scene_version"] != s["version"] or out["exact_prompt"] != s["exact_approved_prompt"]:
                raise ValueError(f"Output provenance mismatch: {path}")
    outputs = sorted((root / "art-direction/outputs").glob("*/*.json"))
    for path in outputs:
        out = read_json(path)
        if (out["scene_id"] != path.parent.name or out["attempt_id"] != path.stem
                or out["attempt_id"] != out["artifact"]["attempt_id"]):
            raise ValueError(f"Output identity mismatch: {path}")
        check_fingerprint(root, out["artifact"])
        if out["exact_prompt"] is not None:
            check_fingerprint(root, out["exact_prompt"])
        if out["inspection_status"] == "pending_actual_pixel_inspection":
            if any(out.get(k) is not None for k in ("observed_description", "observed_cast", "discrepancies", "inspection")):
                raise ValueError(f"Uninspected output cannot assert observed facts: {path}")
            pending += 1
        elif (out["inspection_status"] != "inspected" or not out["observed_description"]
              or not out["inspection"]["inspector"] or not out["inspection"]["date"]
              or out["inspection"]["artifact_sha256"] != out["artifact"]["sha256"]):
            raise ValueError(f"Invalid inspection provenance: {path}")
        if out.get("review_decision"):
            check_fingerprint(root, out["review_decision"]["notes"])
    return {"indexed_scene_count": len(scenes), "output_records": len(outputs), "pending_output_inspections": pending, "coverage": "partial; no automatic production changes"}

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=ROOT)
    subs = parser.add_subparsers(dest="command", required=True)
    sub = subs.add_parser("impact")
    group = sub.add_mutually_exclusive_group(required=True)
    for kind in ("character", "subject", "style"):
        group.add_argument("--" + kind)
    draft = subs.add_parser("preview")
    draft.add_argument("scene_id")
    draft.add_argument("--version", type=int)
    subs.add_parser("validate")
    args = parser.parse_args()
    if args.command == "preview":
        print(preview(args.root, args.scene_id, args.version))
        return
    if args.command == "validate":
        result = validate(args.root)
    else:
        kind = next(k for k in ("character", "subject", "style") if getattr(args, k) is not None)
        result = impact(args.root, kind, getattr(args, kind))
    print(json.dumps(result, indent=2, ensure_ascii=False))

if __name__ == "__main__":
    main()
