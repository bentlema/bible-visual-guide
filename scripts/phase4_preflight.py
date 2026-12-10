"""Read-only evidence and capacity preflight for the finite Genesis capacity trial."""
import argparse
import json
import sys
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

from queue import (CONTINUATION_SCENES, TEST_03, Queue, QueueError, fingerprint,
                   parse_time, require, strict_json, within)

MANIFEST = "production/manifests/phase4-genesis-48-v1.json"
CORRECTION = "genesis-007-v006-v010"
BOISE = ZoneInfo("America/Boise")


def planned_limits(attempts, observed_at, platform_day_cap):
    require(type(platform_day_cap) is int and platform_day_cap >= 0,
            "Platform day allowance must be a nonnegative integer")
    require(len(attempts) == 19, "Rollover requires the confirmed 19-reservation baseline")
    day = parse_time(observed_at).astimezone(BOISE).date()
    # If a reservation and dispatch straddle midnight, protect both Boise dates.
    used_today = sum(any(parse_time(a[k]).astimezone(BOISE).date() == day
                         for k in ("reserved_at", "authorized_at") if k in a) for a in attempts)
    daily = min(48, platform_day_cap)
    return {"baseline_calls": 19, "max_new_calls": 48, "max_generation_calls_total": 67,
            "max_generation_calls_per_day": daily, "daily_timezone": "America/Boise",
            "max_generation_calls_per_run": 1, "boise_day": day.isoformat(),
            "earlier_calls_on_day": used_today, "available_today": max(0, daily - used_today)}


def check_manifest(root, state, review_file):
    manifest_print = fingerprint(root, MANIFEST)
    review_path, _ = within(root, review_file, "production/editorial")
    review = strict_json(review_path)
    require(review.get("manifest") == manifest_print and review.get("decision") == "ready"
            and review.get("reviewer") == "000006",
            "Independent reviewer 000006 must attest the exact manifest bytes")
    rows = strict_json(root / MANIFEST)["scenes"]
    require(len(rows) == 48, "Exactly 48 finite candidates required")
    occupied = {s["id"] for s in state["scenes"]}
    sequences = {s["production_sequence"] for s in state["scenes"]}
    catalog = {s["id"]: s for s in strict_json(root / "catalog/genesis-scene-plan.json")["scenes"]}
    previous = (0, 0)
    for n, row in enumerate(rows, 21):
        sid = row["id"]
        plan = catalog.get(sid, {})
        require(sid not in occupied and plan.get("status") == "not_queued",
                f"Unknown, blocked, recovered or duplicate scene: {sid}")
        require(row["production_sequence"] == f"VBG-{n:06}" and row["production_sequence"] not in sequences,
                f"Duplicate or unexpected production sequence for {sid}")
        require((plan["chapter"], plan["verse_start"]) > previous,
                f"Out-of-order or overlapping passage: {sid}")
        previous = (plan["chapter"], plan["verse_end"])
        occupied.add(sid)
        for key in ("brief", "scene_spec", "prompt"):
            item = row[key]
            require(fingerprint(root, item["path"]) == item, f"Changed {key}: {sid}")
    return manifest_print


def receipt_pair(root, scene, attempt, original):
    """Match the published scene and run receipts without relying on next-occurrence times."""
    rows = []
    for path in (root / "production/runs").glob("*.json"):
        receipt = strict_json(path)
        if receipt.get("queue_run_id") != attempt["run_id"]:
            continue
        if not all((receipt.get("original") or {}).get(k) == original[k]
                   for k in ("path", "bytes", "sha256")):
            continue
        rows.append((path, receipt))
    require(len(rows) == 2, f"Expected scene and run receipts for {attempt['run_id']}")
    scheduler_ids = {r["scheduler"]["run_id"] for _, r in rows}
    require(len(scheduler_ids) == 1 and None not in scheduler_ids, "Receipt scheduler IDs differ")
    require(any(f"-{scene['production_sequence'].lower()}" in p.stem for p, _ in rows),
            "Missing scene-specific receipt")
    for path, receipt in rows:
        if f"-{scene['production_sequence'].lower()}" not in path.stem:
            run = receipt.get("run") or (receipt.get("queue_cli_receipt") or {}).get("run")
            require(run and run["id"] == attempt["run_id"] and run["generation_calls"] == 1
                    and run["scene_ids"] == [scene["id"]], "Worker run receipt differs")
            return next(iter(scheduler_ids))
    raise QueueError("Missing final run receipt")


def proposed_controls(root, review_file, platform_day_cap, now):
    queue = Queue(root)
    with queue.transaction() as state:
        batch = state["parallel_batch"]
        require(batch["id"] == TEST_03 and state["control"].get("stop_reason") == "parallel_test_complete",
                "Test 03 has not closed with all paintings accepted")
        queue.terminal_batch(state)
        require(any(a["batch"] == batch and a["control"] == state["control"]
                    for a in state.get("archived_batches", [])), "Test 03 closure archive is missing")
        scheduler_ids = set()
        for sid in CONTINUATION_SCENES:
            scene = queue.scene(state, sid)
            count = 2 if sid == CORRECTION else 1
            require(scene["status"] == "accepted" and len(scene["artifacts"]) == len(scene["attempts"]) == count,
                    f"Missing accepted original or unexpected attempt count: {sid}")
            for attempt, artifact in zip(scene["attempts"], scene["artifacts"]):
                actual = fingerprint(root, artifact["path"], "assets/originals")
                require(all(actual[k] == artifact[k] for k in actual)
                        and attempt["id"] == artifact["attempt_id"] and attempt["status"] == "saved",
                        f"Saved artifact differs: {sid}")
                scheduler_id = receipt_pair(root, scene, attempt, artifact)
                require(scheduler_id not in scheduler_ids, "Scheduler invocation reused")
                scheduler_ids.add(scheduler_id)
            review = scene["review"]
            require(review["image_sha256"] == actual["sha256"] and review["pixels_inspected"]
                    and review["reviewer"].split("/")[0] == "000006", f"Missing reviewer acceptance: {sid}")
        manifest = check_manifest(root, state, review_file)
        attempts = [attempt for s in state["scenes"] for attempt in s["attempts"]]
        return {"status": "local_evidence_verified", "manifest": manifest,
                "worker_results_to_reconcile": sorted(scheduler_ids),
                "proposed_controls": planned_limits(attempts, now, platform_day_cap),
                "dispatch_authorized": False}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--manifest-review", required=True, type=Path)
    parser.add_argument("--platform-day-cap", type=int, required=True,
                        help="Total daily allowance (use 48 when no lower limit is reported)")
    args = parser.parse_args()
    try:
        result = proposed_controls(Path(__file__).resolve().parents[1], args.manifest_review,
                                   args.platform_day_cap, datetime.now(BOISE).isoformat())
    except (QueueError, ValueError, KeyError, TypeError) as exc:
        print(json.dumps({"status": "blocked", "reason": str(exc), "dispatch_authorized": False}))
        sys.exit(1)
    print(json.dumps(result, indent=2))
