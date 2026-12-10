"""Check release evidence or prepare a disabled finite Genesis capacity trial."""
import argparse
import json
import re
import sys
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

from capacity_likenesses import verify_likenesses
from queue import (CAPACITY_BATCHES, CONTINUATION_SCENES, FINAL_52, PHASE_4, TEST_03, WORKERS, Queue, QueueError, fingerprint, git,
                   parse_time, require, strict_json, within)

MANIFEST = "production/manifests/phase4-genesis-48-v1.json"
REVIEWED_HEAD = "01b0d2781a8b22196a9d9bbecc606c8fbc0f263a"
REVIEWED_MANIFEST = "d1fa8d1fce78312d38be51876d3dcfa40045a1fb5f6188ea4e507593f5ccbc27"
REVIEW_URL = "https://github.com/bentlema/bible-visual-guide/pull/10#pullrequestreview-6288380845"
CORRECTION = "genesis-007-v006-v010"
BOISE = ZoneInfo("America/Boise")


SECOND_MANIFEST = "production/manifests/genesis-100-second-52-v1.json"
SECOND_REVIEW = "production/editorial/genesis-100-second-52-v1-review.json"


def next_batch(prior):
    require(prior in {TEST_03, PHASE_4}, "The finite 100-image test has no further tranche")
    return PHASE_4 if prior == TEST_03 else FINAL_52


def planned_limits(attempts, observed_at, platform_day_cap, tranche=PHASE_4, calls_per_run=1):
    require(type(calls_per_run) is int and 1 <= calls_per_run <= 3, "Supported worker width is one to three")
    require(platform_day_cap is None or (type(platform_day_cap) is int and platform_day_cap >= 0),
            "Platform day allowance must be a nonnegative integer")
    budget = CAPACITY_BATCHES[tranche]
    total = len(attempts) + budget
    day = parse_time(observed_at).astimezone(BOISE).date()
    # If a reservation and dispatch straddle midnight, protect both Boise dates.
    used_today = sum(any(parse_time(a[k]).astimezone(BOISE).date() == day
                         for k in ("reserved_at", "authorized_at") if k in a) for a in attempts)
    daily = total if platform_day_cap is None else min(total, platform_day_cap)
    return {"baseline_calls": len(attempts), "max_new_calls": budget, "max_generation_calls_total": total,
            "max_generation_calls_per_day": daily, "daily_timezone": "America/Boise",
            "max_generation_calls_per_run": calls_per_run, "boise_day": day.isoformat(),
            "earlier_calls_on_day": used_today, "available_today": max(0, daily - used_today)}


def check_manifest(root, state, review_file, tranche=PHASE_4):
    path = MANIFEST if tranche == PHASE_4 else SECOND_MANIFEST
    manifest_print = fingerprint(root, path)
    review_path, _ = within(root, review_file, "production/editorial")
    review = strict_json(review_path)
    require(review.get("manifest") == manifest_print and review.get("decision") == "ready"
            and isinstance(review.get("author"), str) and review["author"].strip()
            and isinstance(review.get("reviewer"), str) and review["reviewer"].strip()
            and review["reviewer"].strip().casefold() != review["author"].strip().casefold(),
            "An independent reviewer must attest the exact manifest bytes")
    source = strict_json(root / path)
    rows = source["scenes"]
    # These catalogs contain historical imports, not the evolving worker queue.
    # A changed catalog needs only a targeted independent overlap assessment.
    for item in source.get("coverage_sources", []):
        if item["path"] in {"catalog/artworks.json", "catalog/recovered-candidates.json"}:
            current = fingerprint(root, item["path"])
            require(current == item or current in review.get("reconciled_coverage_catalogs", []),
                    "Changed artwork coverage requires a targeted duplicate check")
    require(len(rows) == CAPACITY_BATCHES[tranche], "Wrong finite tranche size")
    occupied = {s["id"] for s in state["scenes"]}
    sequences = {s["production_sequence"] for s in state["scenes"]}
    catalog = {s["id"]: s for s in strict_json(root / "catalog/genesis-scene-plan.json")["scenes"]}
    previous = (0, 0)
    for n, row in enumerate(rows, 21 if tranche == PHASE_4 else 69):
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


def receipt_pair(root, scene, attempt, original, owned_run):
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
            # Each scene has a receipt pair with the run snapshot taken at this save.
            end = owned_run["scene_ids"].index(scene["id"]) + 1
            require(run and run["id"] == attempt["run_id"] and run["generation_calls"] == end
                    and run["scene_ids"] == owned_run["scene_ids"][:end], "Worker run receipt differs")
            return next(iter(scheduler_ids)), {
                "original": {k: original[k] for k in ("path", "bytes", "sha256")},
                "receipts": sorted((fingerprint(root, p, "production/runs") for p, _ in rows),
                                   key=lambda item: item["path"])}
    raise QueueError("Missing final run receipt")


def proposed_controls(root, review_file, platform_day_cap, now):
    queue = Queue(root)
    with queue.transaction() as state:
        return closed_evidence(queue, state, review_file, platform_day_cap, now)


def closed_evidence(queue, state, review_file, platform_day_cap, now, calls_per_run=1):
    root = queue.root
    likeness_review = verify_likenesses(root)
    batch = state["parallel_batch"]
    tranche = next_batch(batch["id"])
    require(state["control"].get("stop_reason") in {"parallel_test_complete", "parallel_test_needs_revision"},
            "The previous worker assignments must be terminal with their outcomes recorded")
    queue.terminal_batch(state)
    require(any(a["batch"] == batch and a["control"] == state["control"]
                for a in state.get("archived_batches", [])), "Predecessor archive is missing")
    scheduler_ids = {}
    outputs = {}
    owners = {}
    previous = CONTINUATION_SCENES if tranche == PHASE_4 else state["control"]["allowed_scene_ids"]
    for sid in previous:
        scene = queue.scene(state, sid)
        count = 2 if sid == CORRECTION else 1
        require(scene["status"] in {"accepted", "needs_revision"} and len(scene["artifacts"]) == len(scene["attempts"]) == count,
                f"Missing reviewed original or unexpected attempt count: {sid}")
        for attempt, artifact in zip(scene["attempts"], scene["artifacts"]):
            actual = fingerprint(root, artifact["path"], "assets/originals")
            require(all(actual[k] == artifact[k] for k in actual)
                    and attempt["id"] == artifact["attempt_id"] and attempt["status"] == "saved",
                    f"Saved artifact differs: {sid}")
            owned_run = queue.run(state, attempt["run_id"])
            scheduler_id, saved_evidence = receipt_pair(root, scene, attempt, artifact, owned_run)
            require(owners.setdefault(scheduler_id, owned_run["id"]) == owned_run["id"],
                    "Scheduler occurrence does not match queue invocation")
            outputs[attempt["id"]] = saved_evidence
            scheduler_ids[scheduler_id] = owned_run["worker"]
        review = scene["review"]
        require(review["image_sha256"] == actual["sha256"] and review["pixels_inspected"]
                and review["reviewer"].split("/")[0] == "000006", f"Missing reviewer acceptance: {sid}")
    require(len(set(owners.values())) == len(owners), "Queue invocation split across scheduler occurrences")
    manifest = check_manifest(root, state, review_file, tranche)
    attempts = [attempt for s in state["scenes"] for attempt in s["attempts"]]
    return {"status": "local_evidence_verified", "manifest": manifest, "likeness_review": likeness_review,
            "worker_results_to_reconcile": dict(sorted(scheduler_ids.items())), "originals_and_receipts": outputs,
            "proposed_controls": planned_limits(attempts, now, platform_day_cap, tranche, calls_per_run),
            "dispatch_authorized": False}


TASKS = {"000004": "6b19dccb73c08190a5c4f655a10a4de5", "000005": "6b19dd04b8408190a57e7d6e2403287e"}


def verify_release(root, release, scheduler_ids):
    head = release["closure_commit"]
    require(re.fullmatch(r"[0-9a-f]{40}", head) and release.get("unresolved_requests") == [],
            "Release requires a closed checkpoint and no unresolved requests")
    git(root, "merge-base", "--is-ancestor", head, "HEAD")
    ci = release["push_ci"]
    require(ci["head_sha"] == head and ci["event"] == "push" and ci["conclusion"] == "success"
            and type(ci["run_id"]) is int and ci["run_id"] > 0, "Missing exact closure push CI")
    records = release["worker_results"]
    require(set(records) == set(scheduler_ids), "Worker result IDs differ from saved originals")
    for rid, worker in scheduler_ids.items():
        result = records[rid]
        require(result["task_id"] == TASKS[worker] and result["result_run_id"] == rid
                and result["recorded_status"] == "completed" and result["is_failure_message"] is False
                and parse_time(result["started_at"]) <= parse_time(result["result_created_at"])
                <= parse_time(result["completed_at"]) <= parse_time(release["observed_at"]),
                "Terminal worker result does not match its scheduler occurrence")
    require(set(release["latest_worker_runs"]) == set(TASKS), "Both current worker slots required")
    for worker, latest in release["latest_worker_runs"].items():
        rid = latest["run_id"]
        require(latest["next_run_time"] is None and latest["schedule_status"] in {"paused", "finished"}
                and latest["recorded_status"] == "completed" and latest["result_run_id"] == rid
                and latest["is_failure_message"] is False and
                parse_time(latest["started_at"]) <= parse_time(latest["result_created_at"])
                <= parse_time(latest["completed_at"]) <= parse_time(release["observed_at"]),
                "Worker slot is active, has a future occurrence, or has a stale result")
        if scheduler_ids.get(rid) == worker:
            completed = parse_time(records[rid]["completed_at"])
        else:
            # A later pre-claim zero-call stop can be terminal without producing a new original.
            stop = latest["terminal_stop"]
            require(rid not in scheduler_ids and stop["task_id"] == TASKS[worker] and stop["result_run_id"] == rid
                    and stop["recorded_status"] == "completed"
                    and parse_time(stop["started_at"]) <= parse_time(stop["result_created_at"])
                    <= parse_time(stop["completed_at"]) <= parse_time(release["observed_at"]),
                    "Latest zero-call stop lacks its matching scheduler result")
            completed = parse_time(stop["completed_at"])
            receipts = stop["receipts"]
            require(len(receipts) == 2 and receipts[0]["path"] != receipts[1]["path"], "Both stop receipts required")
            for item in receipts:
                require(item == fingerprint(root, item["path"], "production/runs"), "Changed terminal stop receipt")
                record = strict_json(root / item["path"])
                native = record.get("native_tool")
                count = record.get("native_tool_calls", native.get("observed_calls") if isinstance(native, dict) else None)
                require(record["scheduler"]["run_id"] == rid and record["scheduler"]["task_id"] == TASKS[worker]
                        and type(count) is int and count == 0 and record.get("reservation") is None
                        and record.get("dispatch") is None and not (record.get("original") or {}).get("sha256"),
                        "Latest stop has uncertain call or publication evidence")
        require(parse_time(latest["completed_at"]) == completed and all(
                    latest[k] == (records[rid] if rid in records else stop)[k]
                    for k in ("started_at", "result_created_at")), "Latest result does not match terminal readback")
        require(all(parse_time(records[other]["completed_at"]) <= completed for other in records
                    if scheduler_ids[other] == worker), "Slot result predates its latest paid worker")


def prepare_scene(root, row, review):
    spec = strict_json(root / row["scene_spec"]["path"])
    require(spec["scene_id"] == row["id"] and spec["production_sequence"] == row["production_sequence"]
            and spec["source_brief"] == row["brief"] and spec["candidate_prompt"] == row["prompt"],
            "Scene specification does not describe the exact assigned inputs")
    for item in [*spec["profile_fingerprints"], *spec["editorial_references"]]:
        require(fingerprint(root, item["path"]) == item, "A pinned profile or editorial reference changed")
    return {**{k: row[k] for k in ("id", "title", "passage", "chapter", "verse_start", "verse_end",
                                     "production_sequence", "scene_spec")}, "book": "Genesis",
            "priority": int(row["production_sequence"][4:]) * 10,
            "status": "pending", "brief_path": row["brief"]["path"], "prompt_path": row["prompt"]["path"],
            "reference_paths": [x["path"] for x in spec["editorial_references"]],
            "ready_for_generation": True, "editorial_review": review, "attempts": [], "artifacts": [], "review": None}


def verify_published_evidence(root, head, report, review, release):
    verify_release(root, release, report["worker_results_to_reconcile"])
    require(git(root, "rev-parse", release["closure_commit"] + ":production/queue.json")
            == git(root, "rev-parse", head + ":production/queue.json"), "Closure queue changed since successful CI")
    files = [x["path"] for group in report["originals_and_receipts"].values() for x in
             [group["original"], *group["receipts"]]]
    git(root, "diff", "--quiet", release["closure_commit"], head, "--", *files)
    attest = strict_json(root / review["path"])
    manifest = report["manifest"]
    reviewed = attest["reviewed_commit"]
    if manifest["path"] == MANIFEST and manifest["sha256"] == REVIEWED_MANIFEST:
        require(reviewed == REVIEWED_HEAD and manifest["sha256"] == REVIEWED_MANIFEST
                and attest.get("review_url") == REVIEW_URL, "Exact independent first-tranche review required")
    else:
        require(manifest["path"] in {MANIFEST, SECOND_MANIFEST}
                and (manifest["path"] == MANIFEST or review["path"] == SECOND_REVIEW)
                and re.fullmatch(r"000006/[^/\s]+", attest["reviewer"])
                and re.fullmatch(r"https://github.com/bentlema/bible-visual-guide/pull/[0-9]+#(?:issuecomment-|pullrequestreview-)[0-9]+", attest["review_url"]),
                "Missing independent second-tranche decision")
        combined = strict_json(root / "production/manifests/genesis-100-v1.json")
        require([x["manifest"] for x in combined["tranches"]] == [fingerprint(root, MANIFEST), fingerprint(root, SECOND_MANIFEST)]
                and combined["target_distinct_scenes"] == 100, "Manifest differs from 100-scene roster")
    require(re.fullmatch(r"[0-9a-f]{40}", reviewed), "Expected a reviewed commit SHA")
    git(root, "merge-base", "--is-ancestor", reviewed, head)
    path = manifest["path"]
    require(git(root, "rev-parse", reviewed + ":" + path) == git(root, "rev-parse", head + ":" + path),
            "Manifest differs from reviewed commit")



def validate_active(queue, state):
    batch = state["parallel_batch"]
    root = queue.root
    control = state["control"]
    require(batch["max_new_calls"] == CAPACITY_BATCHES[batch["id"]]
            and batch["workers"] == WORKERS and batch.get("release")
            and batch.get("rollover_source"), "Invalid Phase 4 baseline or audit")
    for key in ("release", "manifest", "manifest_review", "likeness_review"):
        item = batch[key]
        require(fingerprint(root, item["path"]) == item, f"Changed Phase 4 {key}")
    require(batch["manifest"]["path"] == (MANIFEST if batch["id"] == PHASE_4 else SECOND_MANIFEST),
            "Active trial differs from the independently reviewed manifest")
    head = batch["prepared_from"]
    git(root, "merge-base", "--is-ancestor", head, "HEAD")
    for key in ("release", "manifest", "manifest_review", "likeness_review"):
        path = batch[key]["path"]
        require(git(root, "rev-parse", head + ":" + path) == git(root, "hash-object", "--no-filters", str(root/path)),
                "Release evidence differs from published preparation checkpoint")
    release = strict_json(root / batch["release"]["path"])
    before = json.loads(git(root, "show", head + ":production/queue.json"))
    require(next_batch(before["parallel_batch"]["id"]) == batch["id"] and before["archived_batches"][-1]["source_commit"]
            == batch["rollover_source"], "Preparation checkpoint does not match its predecessor")
    immutable_keys = ("prepared_from", "rollover_source", "release", "manifest", "manifest_review", "likeness_review", "continuation_evidence")
    if batch.get("armed_from"):
        disabled = json.loads(git(root, "show", batch["armed_from"] + ":production/queue.json"))["parallel_batch"]
        require(all(batch[k] == disabled[k] for k in immutable_keys), "Armed release evidence changed")
    evidence = closed_evidence(queue, before, batch["manifest_review"]["path"], release["platform_day_cap"], release["observed_at"],
                               release.get("calls_per_worker_run", 1))
    require(evidence["originals_and_receipts"] == batch["continuation_evidence"],
            "Predecessor original or receipt fingerprints differ from rollover")
    require(batch["likeness_review"] == evidence["likeness_review"], "Cast approval changed after preparation")
    verify_published_evidence(root, head, evidence, batch["manifest_review"], release)
    limits = evidence["proposed_controls"]
    require(batch["baseline_calls"] == limits["baseline_calls"] and all(
        control[key] == limits[key] for key in ("max_generation_calls_per_day", "max_generation_calls_total",
                                                "max_generation_calls_per_run", "daily_timezone")),
        "Capacity controls differ from the observed baseline and release allowance")
    rows = strict_json(root / batch["manifest"]["path"])["scenes"]
    require(control["allowed_scene_ids"] == [r["id"] for r in rows], "Phase 4 manifest differs from allowlist")
    for row in rows:
        scene = queue.scene(state, row["id"])
        expected = prepare_scene(root, row, batch["manifest_review"])
        if scene.get("review"):
            require(re.fullmatch(r"000006/[^/\s]+", scene["review"]["reviewer"]), "Independent Phase 4 review required")
        for key in ("brief", "prompt", "scene_spec"):
            require(fingerprint(root, row[key]["path"]) == row[key], "Phase 4 author input changed")
        for key in expected.keys() - {"status", "attempts", "artifacts", "review"}:
            require(expected[key] == scene[key], "Phase 4 scene differs from manifest")


def rollover(queue, expected_head, review_file, release_file):
    root = queue.root
    with queue.transaction(write=True) as state:
        head = queue.require_checkpoint(state, expected_head)
        index = fingerprint(root, release_file, "production/editorial")
        release = strict_json(root / index["path"])
        report = closed_evidence(queue, state, review_file, release["platform_day_cap"], queue.now(),
                                 release.get("calls_per_worker_run", 1))
        review = fingerprint(root, review_file, "production/editorial")
        verify_published_evidence(root, head, report, review, release)
        rows = strict_json(root / report["manifest"]["path"])["scenes"]
        require(all(not any((root / "assets/originals").glob(r["id"] + ".*")) for r in rows),
                "Phase 4 candidate already has a saved original")
        state["scenes"].extend(prepare_scene(root, row, review) for row in rows)
        tranche = next_batch(state["parallel_batch"]["id"])
        limits = report["proposed_controls"]
        state["parallel_batch"] = dict(id=tranche, rollover_source=state["archived_batches"][-1]["source_commit"],
                                       prepared_from=head, manifest=report["manifest"], manifest_review=review,
                                       likeness_review=report["likeness_review"],
                                       release=index, continuation_evidence=report["originals_and_receipts"],
                                       workers=WORKERS, baseline_calls=limits["baseline_calls"],
                                       max_new_calls=limits["max_new_calls"], assignments={})
        state["control"] = {"enabled": False, "mode": "parallel_test", "stop_reason": "awaiting_arm",
                            "stop_after_pilot": False, "allowed_scene_ids": [r["id"] for r in rows],
                            **{k: limits[k] for k in ("max_generation_calls_total", "max_generation_calls_per_run",
                                                      "max_generation_calls_per_day", "daily_timezone")}}
        return {"prepared_from": head, "batch": tranche, "production_enabled": False,
                "dispatch_authorized": False, "limits": limits}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--prepare-from", help="Exact published main SHA for a disabled rollover")
    parser.add_argument("--release", type=Path, help="Published coordinator release evidence")
    parser.add_argument("--manifest-review", required=True, type=Path)
    parser.add_argument("--platform-day-cap", type=int, default=None,
                        help="Actual daily allowance, if reported")
    args = parser.parse_args()
    try:
        root = Path(__file__).resolve().parents[1]
        if args.prepare_from:
            require(args.release, "Supply the release evidence with --prepare-from")
            result = rollover(Queue(root), args.prepare_from, args.manifest_review, args.release)
        else:
            result = proposed_controls(root, args.manifest_review, args.platform_day_cap, datetime.now(BOISE).isoformat())
    except (QueueError, ValueError, KeyError, TypeError) as exc:
        print(json.dumps({"status": "blocked", "reason": str(exc), "dispatch_authorized": False}))
        sys.exit(1)
    print(json.dumps(result, indent=2))
