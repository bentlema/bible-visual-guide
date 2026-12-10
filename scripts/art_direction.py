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
    return {"kind": kind, "identifier": identifier, "indexed_scene_count": len(scenes),
            "coverage": "indexed scenes only; unindexed inherited artwork may also be affected",
            "affected": [{"scene_id": s["scene_id"], "passage": s["passage"],
                          "version": s["version"], "production_sequence": s.get("production_sequence")}
                         for s in scenes if matches(s)]}

def check_fingerprint(root, entry):
    data = repo_path(root, entry["path"]).read_bytes()
    if len(data) != entry["bytes"] or hashlib.sha256(data).hexdigest() != entry["sha256"]:
        raise ValueError(f"Fingerprint mismatch: {entry['path']}")

def check_profile(root, path, id_key, identifier=None):
    p = repo_path(root, path)
    record = read_json(p)
    if record["schema_version"] != 1 or p.stem != f"v{record['version']}" or record[id_key] != p.parent.name:
        raise ValueError(f"Invalid pinned profile: {path}")
    if identifier is not None and record[id_key] != identifier:
        raise ValueError(f"Profile identity mismatch: {path}")
    return record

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
        for entry in [s["source_brief"], s["exact_approved_prompt"], s["editorial_attestation"], *s.get("editorial_references", [])]:
            check_fingerprint(root, entry)
        if s.get("output_record"):
            out = read_json(repo_path(root, s["output_record"]))
            if out["scene_id"] != s["scene_id"] or out["scene_version"] != s["version"] or out["exact_prompt"] != s["exact_approved_prompt"]:
                raise ValueError(f"Output provenance mismatch: {path}")
            if out["attempt_id"] != out["artifact"]["attempt_id"]:
                raise ValueError(f"Output attempt mismatch: {path}")
            check_fingerprint(root, out["artifact"])
            if out["inspection_status"] == "pending_actual_pixel_inspection":
                if out["observed_description"] is not None or out["inspection"] is not None:
                    raise ValueError(f"Uninspected output cannot assert observed facts: {path}")
                pending += 1
            elif not out["observed_description"] or not out["inspection"]:
                raise ValueError(f"Observed description needs inspection provenance: {path}")
    return {"indexed_scene_count": len(scenes), "pending_output_inspections": pending, "coverage": "partial; no automatic production changes"}

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=ROOT)
    subs = parser.add_subparsers(dest="command", required=True)
    sub = subs.add_parser("impact")
    group = sub.add_mutually_exclusive_group(required=True)
    for kind in ("character", "subject", "style"):
        group.add_argument("--" + kind)
    subs.add_parser("validate")
    args = parser.parse_args()
    if args.command == "validate":
        result = validate(args.root)
    else:
        kind = next(k for k in ("character", "subject", "style") if getattr(args, k) is not None)
        result = impact(args.root, kind, getattr(args, kind))
    print(json.dumps(result, indent=2, ensure_ascii=False))

if __name__ == "__main__":
    main()
