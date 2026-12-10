"""Verify owner-approved, stage-specific cast inputs across the entire 100-image test."""
import re

from queue import fingerprint, image_info, require, strict_json

ROSTER = "production/manifests/genesis-100-v1.json"
CAST_REVIEW = "production/editorial/genesis-100-cast-review.json"


def checked(root, item, prefix):
    require(isinstance(item, dict) and isinstance(item.get("path"), str)
            and fingerprint(root, item["path"], prefix) == item, f"Changed or missing {prefix} input")
    return root / item["path"]


def check_approved_look(root, cast):
    cid = cast["character_id"]
    version = cast["life_stage"]
    require(re.fullmatch(r"[a-z0-9-]+", cid) and isinstance(version, str) and version.strip(),
            "Each depicted person needs a stable character and life-stage identity")
    approval = strict_json(checked(root, cast["approval"], "art-direction"))
    require(approval["character_id"] == cid and approval["life_stage"] == version
            and approval["decision"] == "approved" and approval["approved_by"] == "owner"
            and approval["approval_date"] and approval["approval_evidence"].strip(),
            f"Missing individual owner approval for {cid}/{version}")
    profile_path = checked(root, approval["profile"], f"art-direction/characters/{cid}")
    profile = strict_json(profile_path)
    require(profile["character_id"] == cid and any(s["id"] == version for s in profile["life_stages"]),
            f"Approved profile differs for {cid}/{version}")
    portrait = checked(root, approval["portrait"], "art-direction")
    image_info(portrait)
    text = approval["resolved_likeness"]
    require(isinstance(text, str) and text.strip() == text and len(text) >= 20,
            f"Missing resolved appearance for {cid}/{version}")
    return approval["profile"], text


def verify_likenesses(root):
    """The independent inventory identifies people; exact pins bind their looks to each prompt."""
    decision = strict_json(checked(root, fingerprint(root, CAST_REVIEW), "production/editorial"))
    roster_path = checked(root, decision["roster"], "production/manifests")
    require(decision["roster"]["path"] == ROSTER and decision["decision"] == "ready"
            and re.fullmatch(r"000006/[^/\s]+", decision["reviewer"]) and decision["review_evidence"].strip(),
            "Independent review of the complete finite-test cast is required")
    roster = strict_json(roster_path)
    require(roster["target_distinct_scenes"] == 100
            and [t["count"] for t in roster["tranches"]] == [48, 52], "Unexpected finite test roster")
    rows = []
    for tranche in roster["tranches"]:
        rows_here = strict_json(checked(root, tranche["manifest"], "production/manifests"))["scenes"]
        require(len(rows_here) == tranche["count"], "Incomplete tranche")
        rows.extend(rows_here)
    require(len({row["id"] for row in rows}) == 100 and set(decision["scenes"]) == {r["id"] for r in rows},
            "Independent inventory must cover every one of the 100 scenes")
    approved = {}
    distinct = {}
    for row in rows:
        sid = row["id"]
        spec = strict_json(checked(root, row["scene_spec"], f"art-direction/scenes/{sid}"))
        prompt = checked(root, row["prompt"], "production/prompts").read_bytes().decode("utf-8")
        require(spec["scene_id"] == sid and spec["candidate_prompt"] == row["prompt"]
                and spec["intended_description"] == prompt, f"Final prompt differs for {sid}")
        expected = decision["scenes"][sid]
        by_id = {entry["character_id"]: entry for entry in spec["cast"]}
        require(isinstance(expected, list) and len(expected) == len(by_id) == len(spec["cast"])
                and {c["character_id"] for c in expected} == set(by_id), f"Visible cast differs for {sid}")
        for c in expected:
            cid, stage = c["character_id"], c["life_stage"]
            pair = cid, stage
            if pair not in approved:
                approved[pair] = c["approval"], check_approved_look(root, c)
            pin, (profile, likeness) = approved[pair]
            actual = by_id[cid]
            require(pin == c["approval"] == actual.get("approval") and actual["life_stage"] == stage
                    and actual["profile"] == profile["path"] and profile in spec["profile_fingerprints"]
                    and likeness in prompt, f"Unapproved or unresolved appearance for {cid} in {sid}")
            require(distinct.setdefault(likeness.casefold(), cid) == cid,
                    "Different characters cannot use an identical approved appearance description")
    require(approved, "An empty cast inventory cannot release this Genesis test")
    return fingerprint(root, CAST_REVIEW)
