#!/usr/bin/env python3
"""Durable, bounded bookkeeping for native image generation. Never generates images."""

from __future__ import annotations

import argparse
from contextlib import contextmanager
from datetime import datetime, timezone
import fcntl
import hashlib
import json
import os
from pathlib import Path
import re
import struct
import subprocess
import sys
import tempfile
import uuid
from zoneinfo import ZoneInfo
import zlib


class QueueError(Exception):
    pass


STATES = {"pending", "claimed", "generating", "generated", "accepted", "needs_revision", "needs_reconciliation"}
TERMINAL_PAUSES = {"parallel_test_complete", "parallel_test_needs_revision", "parallel_test_partial",
                   "parallel_test_incident_closed"}
CLOSED_GAPS = {"validation_rejected", "claim_cancelled"}
STATES.update(CLOSED_GAPS)
RETIRED = "dispatch_retired"
STATES.add(RETIRED)
RETIRED_SCENE = "genesis-007-v017-v020"
RETIREMENT_BASE = "eb9475ecc801a2fc7c30a1bd4d543f920fee60a6"
RETIRED_RUN = "test03-cont-000012-01"
RETIREMENT_RECEIPT = "production/runs/worker-a-test03-cont-000012-01-1c4f1186-49a8-8329-a396-d489bc2ac3dd"
RETIREMENT_PROOF = "production/runs/test03-000012-terminal-scheduler.json"
RETIREMENT_PROOF_SHA = "129683affbdf4723cb8075c5b6bda067097f4e632c08b23ec1ae760f4fb3054c"
RETIREMENT_PAUSE = "test03_dispatch_retired"
RECOVERY_PAUSE = "test03_awaiting_000012_recovery"
SLOT_FINISHED = {"generated", "accepted", "needs_revision", RETIRED}

MAX_NATIVE_REFS = 5
TEST_03 = "parallel-test-03"
CONFLICT_HEAD = "75578acc33017a80d5c92de005d377ca68e20d53"
RELEASE_RUN = "worker-b-4509f3b4dd7b43829cb42538e6db4c0d"
SCHEDULER_PROOF = "production/runs/parallel-test-03-conflict-evidence.json"
SCHEDULER_HASH = "72c31a86c47dfd15095f4f048b77bde3b5a80ea4b3d52540854acdf0e67368fe"
TEST_02_INCIDENT_HEAD = "cd7bbe110e30ebe7fdb7e0e62e6fe7404dc75f44"
TEST_02_EVIDENCE = {
    "worker-a-21381f2d-52ec-8323-a80f-344e038b014a":
        "a41872779bf876f26732298c70b93aa997088113659a76c518263dbe589b5fb0",
    "worker-b-0ca143fb-0b87-499a-ba8e-02041ca190dd":
        "d00dd2405405ce82a8d37b1bd3e83c0d5dea1d88be76544e7ebe3eedfc84a3f2",
    "parallel-test-02-scheduler-completion":
        "fc5be655d6132dc46d29488d7ef0b4a3469c143773635b36c903f79dd2c6ab16",
}
TEST_03_PROJECT_CAP = 4
LOCAL_LIMIT_RUN = "worker-a-21381f2d-52ec-8323-a80f-344e038b014a"
LOCAL_LIMIT_RECEIPT = f"production/runs/{LOCAL_LIMIT_RUN}.json"
TEST_03_RANGES = {7: [(1, 5), (6, 10), (11, 16), (17, 20), (21, 24)],
                  8: [(1, 5), (6, 12), (13, 14), (15, 19), (20, 22)],
                  9: [(1, 7), (8, 11)]}
TEST_03_SCENES = [f"genesis-{chapter:03}-v{first:03}-v{last:03}"
                  for chapter, ranges in TEST_03_RANGES.items() for first, last in ranges]
WORKERS = ["000004", "000005"]
TEST_02_SCENES = ["genesis-006-v013-v017", "genesis-006-v018-v022"]
KINDS = {"foreground", "scheduled", "background_automation", "inline_automation", "subagent"}


PILOT_SCENES = (TEST_03_SCENES[0], TEST_03_SCENES[6])
CONTINUATION_SCENES = tuple(sid for sid in TEST_03_SCENES if sid not in PILOT_SCENES)
PILOT_REVIEWER = "000006"
CORRECTION_SCENE = "genesis-007-v006-v010"
CORRECTION_BASE = "24c2abd74761f7fb85e2dca7fcd01df29a2f870a"
CORRECTION_AUTHORITY = "3ae990879693ed562766c06735789e12e9eef1a9"
CORRECTION_REVIEW = "https://github.com/bentlema/bible-visual-guide/pull/7#issuecomment-7599175590"
CORRECTION_BRIEF = f"production/scenes/{CORRECTION_SCENE}-text-v2.md"
CORRECTION_PROMPT = f"production/prompts/{CORRECTION_SCENE}-text-v2.txt"
CORRECTION_SPEC = f"art-direction/scenes/{CORRECTION_SCENE}/v2.json"
CORRECTION_ORIGINAL = f"assets/originals/{CORRECTION_SCENE}-attempt-02"
CORRECTION_NOTES = f"production/reviews/{CORRECTION_SCENE}-attempt-02.md"



def text_paths(scene, continuation=False):
    sid = scene["id"]
    require(sid in (CONTINUATION_SCENES if continuation else PILOT_SCENES), "Outside the approved text-only scope")
    return (f"production/scenes/{sid}-text-v1.md", f"production/prompts/{sid}-text-v1.txt")


def require(condition, message):
    if not condition:
        raise QueueError(message)


def timestamp():
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def parse_time(value):
    try:
        result = datetime.fromisoformat(value.replace("Z", "+00:00"))
        require(result.tzinfo is not None, "Timestamps must include a timezone")
        return result
    except (ValueError, TypeError, AttributeError) as exc:
        raise QueueError("Invalid recorded timestamp") from exc


def strict_json(path):
    def pairs(items):
        result = {}
        for key, value in items:
            require(key not in result, f"Duplicate JSON key: {key}")
            result[key] = value
        return result

    def invalid(value):
        raise QueueError(f"Invalid JSON number: {value}")

    try:
        return json.loads(path.read_text(encoding="utf-8"), object_pairs_hook=pairs, parse_constant=invalid)
    except (OSError, ValueError) as exc:
        raise QueueError(f"Cannot read JSON from {path.name}: {exc}") from exc


def atomic_json(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    descriptor, temporary = tempfile.mkstemp(prefix=".queue-", suffix=".tmp", dir=path.parent)
    try:
        with os.fdopen(descriptor, "w", encoding="utf-8") as stream:
            json.dump(value, stream, indent=2, ensure_ascii=False, allow_nan=False)
            stream.write("\n")
            stream.flush()
            os.fsync(stream.fileno())
        os.replace(temporary, path)
        directory = os.open(path.parent, os.O_RDONLY)
        try:
            os.fsync(directory)
        finally:
            os.close(directory)
    finally:
        if os.path.exists(temporary):
            os.unlink(temporary)


def within(root, value, prefix=None):
    path = Path(value)
    if not path.is_absolute():
        path = root / path
    path = path.resolve()
    require(path.is_relative_to(root), "Path must remain inside this repository")
    relative = path.relative_to(root).as_posix()
    if prefix:
        require(relative.startswith(prefix + "/"), f"Path must be under {prefix}/")
    require(path.is_file(), f"Required file is absent: {relative}")
    return path, relative


def fingerprint(root, value, prefix=None):
    path, relative = within(root, value, prefix)
    data = path.read_bytes()
    require(bool(data), f"File is empty: {relative}")
    return {"path": relative, "sha256": hashlib.sha256(data).hexdigest(), "bytes": len(data)}


def image_info(path):
    """Check PNG chunk integrity or JPEG framing and obtain dimensions; not a visual review."""
    data = path.read_bytes()
    if data.startswith(b"\x89PNG\r\n\x1a\n"):
        position = 8
        dimensions = None
        saw_data = False
        while position + 12 <= len(data):
            length = struct.unpack(">I", data[position:position + 4])[0]
            kind = data[position + 4:position + 8]
            end = position + 12 + length
            require(end <= len(data), "Truncated PNG chunk")
            payload = data[position + 8:position + 8 + length]
            crc = struct.unpack(">I", data[position + 8 + length:end])[0]
            require(zlib.crc32(kind + payload) & 0xFFFFFFFF == crc, "PNG checksum failure")
            if kind == b"IHDR":
                require(position == 8 and length == 13, "Invalid PNG header")
                dimensions = struct.unpack(">II", payload[:8])
            if kind == b"IDAT":
                saw_data = True
            if kind == b"IEND":
                require(length == 0 and end == len(data) and saw_data and dimensions, "Incomplete PNG")
                width, height = dimensions
                require(width > 0 and height > 0, "Invalid image dimensions")
                return {"mime_type": "image/png", "width": width, "height": height}
            position = end
        raise QueueError("PNG has no complete end marker")
    if data.startswith(b"\xff\xd8"):
        require(data.endswith(b"\xff\xd9"), "Truncated JPEG")
        position = 2
        dimensions = None
        while position < len(data) - 2:
            require(data[position] == 255, "Invalid JPEG segment")
            while position < len(data) and data[position] == 255:
                position += 1
            require(position < len(data), "Truncated JPEG marker")
            kind = data[position]
            position += 1
            if kind == 0xDA:
                break
            if kind in {0x01, 0xD8, 0xD9} or 0xD0 <= kind <= 0xD7:
                continue
            require(position + 2 <= len(data), "Truncated JPEG length")
            length = struct.unpack(">H", data[position:position + 2])[0]
            require(length >= 2 and position + length <= len(data), "Invalid JPEG length")
            if kind in {0xC0, 0xC1, 0xC2, 0xC3, 0xC5, 0xC6, 0xC7, 0xC9, 0xCA, 0xCB, 0xCD, 0xCE, 0xCF}:
                require(length >= 8, "Invalid JPEG frame")
                height, width = struct.unpack(">HH", data[position + 3:position + 7])
                dimensions = (width, height)
            position += length
        require(dimensions is not None and min(dimensions) > 0, "JPEG frame dimensions unavailable")
        return {"mime_type": "image/jpeg", "width": dimensions[0], "height": dimensions[1]}
    raise QueueError("Original image must be a complete PNG or JPEG")


def git(root, *arguments):
    try:
        result = subprocess.run(["git", "-C", str(root), *arguments], check=True, capture_output=True,
                                text=True, timeout=30, env={**os.environ, "GIT_TERMINAL_PROMPT": "0"})
    except (subprocess.SubprocessError, OSError) as exc:
        # Do not echo credentials, remote URLs, or command stderr into receipts.
        raise QueueError("Git verification failed; reconcile repository access/state before proceeding") from exc
    return result.stdout.strip()


def verify_publication(root, repository):
    """Only an exact, clean, currently published main head can authorize paid work."""
    require(re.fullmatch(r"[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+", repository or ""), "Invalid repository identity")
    remote = git(root, "remote", "get-url", "--push", "origin")
    canonical_suffix = repository + ".git"
    require(remote.endswith("/" + canonical_suffix) or remote.endswith(":" + canonical_suffix)
            or remote.endswith("/" + repository), "Origin does not match the queue repository")
    require(not git(root, "status", "--porcelain", "--untracked-files=all"),
            "Commit and publish all work before begin/authorize")
    head = git(root, "rev-parse", "HEAD")
    remote_result = git(root, "ls-remote", "--exit-code", "origin", "refs/heads/main")
    lines = remote_result.splitlines()
    require(len(lines) == 1 and lines[0].split()[1] == "refs/heads/main", "Remote main was not resolved uniquely")
    require(lines[0].split()[0] == head, "Local HEAD is not the live published main; reconcile before proceeding")
    return head


def text_only_preflight(root, prompt, capability_file):
    require(capability_file is not None, "Missing text-only tool evidence")
    evidence = strict_json(Path(capability_file))
    require(evidence.get("access") == "available" and evidence.get("tool") == "image_gen__imagegen"
            and evidence.get("original_access") in {"local_file", "data_url"}
            and evidence.get("parameters") == {"prompt": (root / prompt).read_bytes().decode("utf-8"),
                                               "transparent_background": False},
            "Require native exact-original access and exact text-only parameters")
    scratch = Path(evidence["scratch_directory"]).resolve(strict=True)
    require(scratch.is_dir() and not scratch.is_relative_to(root), "Require external original staging")
    with tempfile.TemporaryFile(dir=scratch) as probe:
        probe.write(b"original")
        probe.seek(0)
        require(probe.read() == b"original", "Original staging readback failed")


class Queue:
    def __init__(self, root, publication_checker=verify_publication, now=timestamp):
        self.root = Path(root).resolve()
        self.path = self.root / "production" / "queue.json"
        self.publication_checker = publication_checker
        self.now = now

    @contextmanager
    def transaction(self, write=False):
        lock_path = self.root / ".production.lock"
        flags = os.O_CREAT | os.O_RDWR | getattr(os, "O_NOFOLLOW", 0)
        descriptor = os.open(lock_path, flags, 0o600)
        try:
            fcntl.flock(descriptor, fcntl.LOCK_EX)
            require(self.path.resolve().is_relative_to(self.root), "Queue path escapes repository")
            state = strict_json(self.path)
            self.validate_state(state)
            yield state
            if write:
                self.validate_state(state)
                atomic_json(self.path, state)
        finally:
            fcntl.flock(descriptor, fcntl.LOCK_UN)
            os.close(descriptor)

    def validate_state(self, state):
        require(isinstance(state, dict) and state.get("schema_version") == 1, "Unsupported queue schema")
        control = state.get("control", {})
        require(isinstance(control.get("enabled"), bool), "control.enabled must be Boolean")
        for name in ("max_generation_calls_total", "max_generation_calls_per_run", "max_generation_calls_per_day"):
            require(type(control.get(name)) is int and control[name] >= 0, f"Invalid control.{name}")
        try:
            ZoneInfo(control["daily_timezone"])
        except (KeyError, ValueError, TypeError) as exc:
            raise QueueError("Invalid daily timezone") from exc
        scenes, runs = state.get("scenes"), state.get("runs")
        require(isinstance(scenes, list) and isinstance(runs, list), "Scenes and runs must be lists")
        ids = [scene.get("id") for scene in scenes]
        require(all(isinstance(item, str) and re.fullmatch(r"[a-z0-9][a-z0-9-]+", item) for item in ids)
                and len(ids) == len(set(ids)), "Scene IDs must be unique stable slugs")
        allowlist = control.get("allowed_scene_ids")
        require(isinstance(allowlist, list) and len(allowlist) == len(set(allowlist))
                and set(allowlist) <= set(ids), "Invalid scene allowlist")
        run_ids = [run.get("id") for run in runs]
        require(all(isinstance(item, str) and item for item in run_ids) and len(run_ids) == len(set(run_ids)),
                "Run IDs must be unique")
        counts = {run_id: 0 for run_id in run_ids}
        attempts, dispatches = set(), set()
        for scene in scenes:
            require(scene.get("status") in STATES, f"Invalid scene status: {scene['id']}")
            require(isinstance(scene.get("attempts"), list) and isinstance(scene.get("artifacts"), list),
                    "Scene attempts/artifacts must be lists")
            if scene["status"] == "pending":
                require(not scene["attempts"] and not scene["artifacts"] and not scene.get("claim"),
                        "A previously attempted scene cannot silently return to pending")
            if scene["status"] in {"claimed", "generating"}:
                require(scene.get("claim", {}).get("run_id") in counts, "Active scene has no valid owner")
            for attempt in scene["attempts"]:
                require(attempt.get("id") and attempt["id"] not in attempts, "Duplicate or absent attempt ID")
                attempts.add(attempt["id"])
                require(attempt.get("run_id") in counts, "Attempt references an unknown run")
                require(attempt.get("status") in {"reserved", "dispatched", "saved", "needs_reconciliation", "validation_rejected", RETIRED}, "Invalid attempt state")
                parse_time(attempt.get("reserved_at"))
                if attempt.get("dispatch_id"):
                    require(attempt["dispatch_id"] not in dispatches, "Duplicate dispatch ID")
                    dispatches.add(attempt["dispatch_id"])
                if attempt.get("status") in {"dispatched", "saved", "validation_rejected"}:
                    require(re.fullmatch(r"[a-f0-9]{32}", attempt.get("dispatch_id", "")), "Attempt has no durable dispatch ID")
                    parse_time(attempt.get("authorized_at"))
                counts[attempt["run_id"]] += 1
            if scene["status"] in {"generating", "generated", "accepted", "needs_revision"}:
                require(bool(scene["attempts"]), "Scene state has no generation attempt")
            if scene["status"] in {"generated", "accepted", "needs_revision"}:
                require(bool(scene["artifacts"]), "Scene state has no saved image")
            if scene["status"] == "accepted":
                review = scene.get("review") or {}
                require(review.get("decision") == "accept" and review.get("pixels_inspected") is True,
                        "Accepted scene has no recorded visual acceptance")
        for scene in scenes:
            if scene["status"] == RETIRED or any(a["status"] == RETIRED for a in scene["attempts"]):
                require(scene["id"] == RETIRED_SCENE and (
                    state.get("parallel_batch", {}).get("retired_dispatch")
                    or any(e["batch"].get("retired_dispatch") for e in state.get("archived_batches", []))),
                    "Retired dispatch lacks its exact audit record")
        for run in runs:
            require(type(run.get("generation_calls")) is int and run["generation_calls"] == counts[run["id"]],
                    "Run count differs from the immutable attempt ledger")
        require(not any(s["status"] in CLOSED_GAPS or any(a["status"] == "validation_rejected"
                        for a in s["attempts"]) for s in scenes)
                or state.get("parallel_batch", {}).get("incident_closure")
                or any(e["batch"].get("incident_closure") for e in state.get("archived_batches", [])),
                "Terminal incident records require an audited closure")
        if control.get("mode") == "parallel_test":
            self.validate_parallel(state, len(attempts))
            self.validate_archives(state)
        else:
            require("archived_batches" not in state, "Parallel history requires parallel mode")
        for path, expected in state.get("source_integrity", {}).items():
            require(fingerprint(self.root, path)["sha256"] == expected, f"Immutable source checksum mismatch: {path}")

    def scene(self, state, scene_id):
        return next((scene for scene in state["scenes"] if scene["id"] == scene_id), None) or self.missing(scene_id)

    @staticmethod
    def missing(scene_id):
        raise QueueError(f"Unknown scene: {scene_id}")

    def run(self, state, run_id):
        run = next((run for run in state["runs"] if run["id"] == run_id), None)
        require(run is not None, "Unknown run; claim work first")
        return run

    def limits(self, state, run_id=None):
        control = state["control"]
        zone = ZoneInfo(control["daily_timezone"])
        today = parse_time(self.now()).astimezone(zone).date()
        attempts = [attempt for scene in state["scenes"] for attempt in scene["attempts"]]
        total = len(attempts)
        daily = sum(parse_time(attempt.get("authorized_at", attempt["reserved_at"])).astimezone(zone).date() == today for attempt in attempts)
        per_run = sum(attempt["run_id"] == run_id for attempt in attempts)
        return {"reserved_calls_total": total, "reserved_calls_today": daily, "reserved_calls_run": per_run,
                "remaining_total": max(0, control["max_generation_calls_total"] - total),
                "remaining_today": max(0, control["max_generation_calls_per_day"] - daily),
                "remaining_run": max(0, control["max_generation_calls_per_run"] - per_run),
                "day": today.isoformat(), "timezone": control["daily_timezone"]}


    @staticmethod
    def slot(batch, worker):
        assigned = batch["assignments"].get(worker)
        if assigned is None:
            return []
        return assigned if batch["id"] == TEST_03 else [assigned]

    def assignments(self, batch):
        return [a for worker in batch["workers"] for a in self.slot(batch, worker)]

    @staticmethod
    def reference_cap(scene, maximum=MAX_NATIVE_REFS):
        paths = scene["reference_paths"]
        require(isinstance(paths, list) and 1 <= len(paths) <= maximum
                and all(isinstance(path, str) for path in paths) and len(paths) == len(set(paths)), f"{scene['id']} requires 1–{maximum} distinct native references")

    def validate_parallel(self, state, attempt_count):
        """Additive schema-1 extension. Pilot history remains immutable."""
        control = state["control"]
        batch = state.get("parallel_batch")
        require(isinstance(batch, dict), "Parallel batch missing")
        require(re.fullmatch(r"[a-z0-9-]+", batch.get("id", "")), "Invalid batch identity")
        workers = batch.get("workers")
        require(workers == WORKERS, "Unknown worker pool")
        baseline, budget = batch.get("baseline_calls"), batch.get("max_new_calls")
        multi = batch["id"] == TEST_03
        expected_calls, per_run = (12, 6) if multi else (2, 1)
        retirement = batch.get("retired_dispatch")
        if retirement is not None:
            self.validate_retirement(state, retirement)
        correction = batch.get("correction")
        if correction is not None:
            self.validate_correction(state, correction)
            expected_calls += 1
        pilot = batch.get("text_only_pilot")
        require("text_continuation" not in batch or pilot is not None, "Continuation requires pilot history")
        if pilot is not None:
            require(multi and pilot.get("version") == 1, "Invalid text-only pilot")
            per_run = 1
            reviews = pilot["reviews"]
            require(isinstance(reviews, dict) and (not reviews or set(reviews) == set(PILOT_SCENES)),
                    "Pilot requires both independent decisions")
            require(reviews or not control["enabled"], "Pilot awaits independent review")
            for sid in reviews:
                self.check_pilot_review(self.scene(state, sid), reviews[sid])
            continuation = batch.get("text_continuation")
            if continuation is not None:
                require(set(reviews) == set(PILOT_SCENES), "Both pilot attestations required")
                self.validate_text_continuation(state, continuation)
            else:
                for sid in CONTINUATION_SCENES:
                    require(self.scene(state, sid)["status"] == "pending", "Outside the two-scene pilot")
        require(type(baseline) is int and type(budget) is int and baseline >= 0 and 0 <= budget <= expected_calls,
                "Invalid bounded test budget")
        require(baseline <= attempt_count <= baseline + budget, "Parallel test attempt ledger exceeds its budget")
        require(control["max_generation_calls_total"] <= baseline + budget
                and control["max_generation_calls_per_run"] <= per_run, "Parallel limits exceed the authorized test")
        allowed = set(control["allowed_scene_ids"])
        if batch["id"] == "parallel-test-02":
            require(baseline == 5 and control["allowed_scene_ids"] == TEST_02_SCENES
                    and batch.get("rollover_source"), "Test 02 must preserve five calls and use the two approved scenes")
        if multi:
            require(baseline == 6 and control["allowed_scene_ids"] == TEST_03_SCENES
                    and batch.get("rollover_source"), "Test 03 requires six prior reservations and the canonical 12 scenes")
        if batch.get("rollover_source"):
            require(budget == len(allowed) + int(correction is not None) == expected_calls
                    and control["max_generation_calls_total"] == baseline + budget
                    and control["max_generation_calls_per_day"] == baseline + len(allowed)
                    and control["max_generation_calls_per_run"] == per_run
                    and control["daily_timezone"] == "America/Boise", "Rollover controls mismatch")
            require(bool(batch.get("armed_from")) or (
                not control["enabled"] and control.get("stop_reason") == "awaiting_arm"
                and not batch["assignments"] and attempt_count == baseline), "Rollover batch is not armed")
            if batch.get("armed_from"):
                require(re.fullmatch(r"[a-f0-9]{40}", batch["armed_from"]), "Invalid arming checkpoint")
                parse_time(batch.get("armed_at"))
        require(len(allowed) <= budget, "Too many allowed test scenes")
        require(sum(len(s["attempts"]) for s in state["scenes"] if s["id"] not in allowed) == baseline,
                "Historical attempt count differs from the frozen baseline")
        require(all(len(s["attempts"]) <= (2 if correction and s["id"] == CORRECTION_SCENE else 1)
                    for s in state["scenes"] if s["id"] in allowed),
                "Test scenes permit at most one attempt each")
        sequences = [s.get("production_sequence") for s in state["scenes"]]
        require(all(isinstance(x, str) and re.fullmatch(r"VBG-\d{6}", x) for x in sequences)
                and len(set(sequences)) == len(sequences), "Missing or duplicate production sequence")
        for scene in state["scenes"]:
            require(type(scene.get("ready_for_generation")) is bool, "Editorial readiness must be Boolean")
            if scene["id"] in allowed:
                require(scene["ready_for_generation"] and not scene.get("blocked_reason") and scene.get("prompt_path"),
                        "Blocked or unprepared scene in test allowlist")
                if batch.get("rollover_source"):
                    self.check_editorial(scene)
                if multi:
                    self.reference_cap(scene)
                    sequence = 9 + TEST_03_SCENES.index(scene["id"])
                    require(scene["production_sequence"] == f"VBG-{sequence:06}", "Invalid Test 03 sequence")
        assignments = batch.get("assignments")
        require(isinstance(assignments, dict) and set(assignments) <= set(workers), "Invalid assignments")
        if batch.get("rollover_source"):
            require(not assignments or set(assignments) == set(workers), "Partial worker assignments")
        seen_scenes, seen_ids, owned_runs = set(), set(), {}
        for worker in assignments:
            if multi:
                slot_index = workers.index(worker)
                require(isinstance(assignments[worker], list)
                        and [a["scene_id"] for a in assignments[worker]] == TEST_03_SCENES[6*slot_index:6*(slot_index+1)],
                        "Test 03 slot must contain its six distinct canonical assignments")
            earlier_unsaved = False
            for assignment in self.slot(batch, worker):
                sid = assignment.get("scene_id")
                aid = assignment.get("id", "")
                require(sid in allowed and sid not in seen_scenes, "Duplicate or unapproved assignment")
                require(re.fullmatch(r"[a-f0-9]{32}", aid) and aid not in seen_ids, "Invalid or duplicate assignment ID")
                require(assignment.get("batch_id") == batch["id"], "Assignment belongs to a different batch")
                parse_time(assignment.get("assigned_at"))
                require(re.fullmatch(r"[a-f0-9]{40}", assignment.get("source_commit", "")), "Invalid assignment checkpoint")
                if batch["id"] == "parallel-test-02":
                    require(sid == TEST_02_SCENES[workers.index(worker)], "Unexpected Test 02 worker scene")
                seen_scenes.add(sid)
                seen_ids.add(aid)
                scene = self.scene(state, sid)
                # The ordered first-attempt assignment always belongs to its original run.
                if correction and sid == CORRECTION_SCENE:
                    scene = {**scene, "claim": correction["prior_claim"], "attempts": scene["attempts"][:1],
                             "status": "needs_revision"}
                run_id = assignment.get("run_id")
                if run_id is None:
                    require(scene["status"] == "pending" and not scene.get("claim"), "Unclaimed assignment is not pending")
                else:
                    require(not earlier_unsaved, "Worker advanced before saving its prior original")
                    run = self.run(state, run_id)
                    claim = scene.get("claim", {})
                    require(claim.get("run_id") == run_id and claim.get("worker") == worker
                            and claim.get("assignment_id") == aid and run.get("worker") == worker
                            and run.get("batch_id") == batch["id"] and scene["status"] != "pending",
                            "Worker ownership does not match its durable assignment")
                    require(all(attempt["run_id"] == run_id for attempt in scene["attempts"]),
                            "Attempt does not belong to the assigned worker")
                    owned_runs.setdefault(run_id, []).append(assignment)
                if multi and scene["status"] not in SLOT_FINISHED:
                    earlier_unsaved = True
        if correction and correction["assignment"]["run_id"]:
            assignment = correction["assignment"]
            require(assignment["id"] not in seen_ids and assignment["run_id"] not in owned_runs,
                    "Correction reuses an assignment or run")
            owned_runs[assignment["run_id"]] = [assignment]
        release = batch.get("claim_release")
        if release is not None:
            require(multi, "Unexpected release ledger")
            self.validate_release(state, release)
        for run in state["runs"]:
            if release and run["id"] == RELEASE_RUN:
                require(run["id"] not in owned_runs, "Released invocation cannot own work")
                continue
            if run.get("batch_id") != batch["id"]:
                continue
            owned = owned_runs.get(run["id"], [])
            require(owned and run["scene_ids"] == [a["scene_id"] for a in owned]
                    and run["assignment_id"] == owned[0]["id"]
                    and len(owned) <= per_run, "Run must match its durable assignments")
        for scene in state["scenes"]:
            if scene["id"] in allowed and scene["status"] != "pending":
                require(scene["id"] in seen_scenes and scene.get("claim", {}).get("run_id") in owned_runs,
                        "Test scene has no assigned owner")
        if multi:
            self.validate_continuations(state)
        if batch.get("incident_closure"):
            self.validate_test02_closure(state)
        else:
            require(not any(self.scene(state, sid)["status"] in CLOSED_GAPS for sid in allowed),
                    "Incident outcomes cannot be assigned as new work")

    def validate_continuations(self, state):
        batch = state["parallel_batch"]
        events = batch.get("continuations", [])
        require(isinstance(events, list), "Invalid continuation ledger")
        seen, slots = set(), set()
        for event in events:
            assignment = next((a for a in self.slot(batch, event["worker"]) if a["id"] == event["assignment_id"]), None)
            require(assignment is not None and assignment["run_id"] in (None, event["new_run_id"])
                    and event["assignment_id"] not in slots and event["new_run_id"] not in seen,
                    "Continuation does not match a unique unstarted assignment")
            slots.add(event["assignment_id"])
            seen.add(event["new_run_id"])
            git(self.root, "merge-base", "--is-ancestor", event["source_commit"], "HEAD")
            before = json.loads(git(self.root, "show", f"{event['source_commit']}:production/queue.json"))
            before_batch = before["parallel_batch"]
            previous = self.slot(before_batch, event["worker"])
            require(before_batch["id"] == TEST_03 and self.may_resume_test03(before)
                    and before_batch.get("continuations", []) == events[:len(seen)-1]
                    and previous, "Continuation checkpoint differs")
            next_entry = next((a for a in previous if a["run_id"] is None), {})
            require(next_entry.get("id") == assignment["id"]
                    and all(self.scene(before, a["scene_id"])["status"] in SLOT_FINISHED
                            for a in previous if a["run_id"] is not None)
                    and not any(r["id"] == event["new_run_id"] for r in before["runs"]),
                    "Continuation checkpoint has in-flight work or is not unstarted")
            parse_time(event["recorded_at"])
        for worker in batch["workers"]:
            previous_run = None
            for assignment in self.slot(batch, worker):
                rid = assignment["run_id"]
                if rid and previous_run and rid != previous_run:
                    require(any(e["assignment_id"] == assignment["id"] and e["new_run_id"] == rid for e in events),
                            "A new invocation must use the audited continuation")
                previous_run = rid

    def terminal_batch(self, state):
        control = state["control"]
        batch = state["parallel_batch"]
        require(not control["enabled"] and control.get("stop_reason") in TERMINAL_PAUSES,
                "Batch must be terminal and paused after review")
        parse_time(control.get("paused_at"))
        require(set(batch["assignments"]) == set(batch["workers"]), "Terminal batch lacks both assignments")
        allowed = control["allowed_scene_ids"]
        require(len(allowed) + int("correction" in batch) == batch["max_new_calls"], "Terminal batch lacks its finite allowlist")
        if control["stop_reason"] == "parallel_test_incident_closed":
            self.validate_test02_closure(state)
            return
        partial = control["stop_reason"] == "parallel_test_partial"
        require(not partial or batch["id"] == TEST_03, "Only Test 03 may close with unstarted scenes")
        require(not any(s["status"] in {"claimed", "generating", "generated", "needs_reconciliation"}
                        for s in state["scenes"]), "Batch has unfinished scenes")
        require(all(a["status"] in {"saved", "validation_rejected"} for s in state["scenes"] for a in s["attempts"]),
                "Batch has unresolved attempts")
        for sid in allowed:
            scene = self.scene(state, sid)
            if partial and scene["status"] == "pending":
                continue
            review = scene.get("review") or {}
            decision = {"accepted": "accept", "needs_revision": "needs_revision"}.get(scene["status"])
            expected = 2 if batch.get("correction") and sid == CORRECTION_SCENE else 1
            require(decision and len(scene["attempts"]) == len(scene["artifacts"]) == expected
                    and review.get("decision") == decision and review.get("pixels_inspected") is True
                    and review.get("reviewer") and review["reviewer"] != scene["attempts"][-1]["run_id"]
                    and scene["artifacts"][-1].get("attempt_id") == scene["attempts"][-1]["id"],
                    "Terminal scene lacks its saved attempt and independent review")
        all_accepted = all(self.scene(state, sid)["status"] == "accepted" for sid in allowed)
        expected_reason = "parallel_test_complete" if all_accepted else "parallel_test_needs_revision"
        require((partial and any(self.scene(state, sid)["status"] == "pending" for sid in allowed))
                or control["stop_reason"] == expected_reason, "Terminal outcomes do not match the pause reason")

    def validate_archives(self, state):
        archives = state.get("archived_batches", [])
        require(isinstance(archives, list), "Invalid parallel archive")
        seen_batches, seen_assignments, seen_scenes = set(), set(), set()
        active = state["parallel_batch"]
        require(not active.get("rollover_source") or archives, "Missing rollover archive")
        if archives and active.get("armed_from"):
            arm_head = active["armed_from"]
            git(self.root, "merge-base", "--is-ancestor", arm_head, "HEAD")
            prepared = json.loads(git(self.root, "show", f"{arm_head}:production/queue.json"))
            require(prepared["parallel_batch"]["id"] == active["id"]
                    and prepared["parallel_batch"]["rollover_source"] == active["rollover_source"]
                    and prepared["control"].get("stop_reason") == "awaiting_arm"
                    and not prepared["control"]["enabled"], "Arming lacks an exact published prepared batch")
            mutable = {"status", "claim", "attempts", "artifacts", "review", "reconciliation", "coverage_gap"}
            for sid in prepared["control"]["allowed_scene_ids"]:
                before, after = self.scene(prepared, sid), self.scene(state, sid)
                require({k: v for k, v in before.items() if k not in mutable}
                        == {k: v for k, v in after.items() if k not in mutable}, "Armed editorial scene changed")
            require(prepared["control"]["allowed_scene_ids"] == state["control"]["allowed_scene_ids"],
                    "Armed scene allowlist changed")
        for index, entry in enumerate(archives):
            source = entry["source_commit"]
            require(re.fullmatch(r"[a-f0-9]{40}", source), "Invalid archive checkpoint")
            git(self.root, "merge-base", "--is-ancestor", source, "HEAD")
            snapshot = json.loads(git(self.root, "show", f"{source}:production/queue.json"))
            require(snapshot["repository"] == state["repository"]
                    and snapshot.get("archived_batches", []) == archives[:index]
                    and entry["control"] == snapshot["control"]
                    and entry["batch"] == snapshot["parallel_batch"], "Archived controls or batch differ from checkpoint")
            require(snapshot.get("source_integrity") == state.get("source_integrity"),
                    "Archived Scripture integrity ledger changed")
            require(state["scenes"][:len(snapshot["scenes"])] == snapshot["scenes"]
                    and state["runs"][:len(snapshot["runs"])] == snapshot["runs"],
                    "Archived scene or run ledger changed")
            attempt_count = sum(len(s["attempts"]) for s in snapshot["scenes"])
            self.validate_parallel(snapshot, attempt_count)
            self.terminal_batch(snapshot)
            batch_id = entry["batch"]["id"]
            assigned = {a["id"] for a in self.assignments(entry["batch"])}
            allowed = set(entry["control"]["allowed_scene_ids"])
            require(batch_id not in seen_batches and not assigned & seen_assignments and not allowed & seen_scenes,
                    "Archive reuses a batch, assignment or scene")
            seen_batches.add(batch_id)
            seen_assignments.update(assigned)
            seen_scenes.update(allowed)
            if batch_id == active["id"]:
                require(index == len(archives) - 1 and active == entry["batch"]
                        and state["control"] == entry["control"], "Archived active batch changed")
        if archives and active["id"] != archives[-1]["batch"]["id"]:
            require(active.get("rollover_source") == archives[-1]["source_commit"],
                    "Active batch is missing its predecessor")
            require(not seen_scenes.intersection(state["control"]["allowed_scene_ids"])
                    and not seen_assignments.intersection(a["id"] for a in self.assignments(active)),
                    "Active batch reuses historical scenes or assignments")

    def require_checkpoint(self, state, expected_head):
        require(re.fullmatch(r"[a-f0-9]{40}", expected_head), "Expected exact published main SHA")
        head = self.publication_checker(self.root, state["repository"])
        require(head == expected_head, "Published main differs from expected head")
        return head

    def archive_batch(self, state, batch_id, head):
        require(state["control"].get("mode") == "parallel_test"
                and state["parallel_batch"]["id"] == batch_id, "Current batch identity differs")
        self.terminal_batch(state)
        archives = state.setdefault("archived_batches", [])
        require(not any(e["batch"]["id"] == batch_id for e in archives), "Batch already archived")
        entry = {"source_commit": head, "control": state["control"], "batch": state["parallel_batch"]}
        archives.append(entry)
        return entry

    def close_batch(self, batch_id, expected_head):
        with self.transaction(write=True) as state:
            head = self.require_checkpoint(state, expected_head)
            return self.archive_batch(state, batch_id, head)

    def test02_closure(self, prior, head, closed_at):
        require(prior["parallel_batch"]["id"] == "parallel-test-02" and not prior["control"]["enabled"]
                and prior["control"]["stop_reason"] == "reconciliation_required", "Not the paused Test 02 incident")
        receipts, data = {}, {}
        for name, expected in TEST_02_EVIDENCE.items():
            path = f"production/runs/{name}.json"
            evidence = fingerprint(self.root, path)
            require(evidence["sha256"] == expected, "Test 02 requires the exact independent incident evidence")
            require(git(self.root, "rev-parse", f"{head}:{path}")
                    == git(self.root, "hash-object", "--no-filters", str(self.root / path)),
                    "Incident evidence must already be published")
            receipts[name] = evidence
            data[name] = strict_json(self.root / path)
        scheduler = data["parallel-test-02-scheduler-completion"]["workers"]
        outcomes = []
        prior_states = ("needs_reconciliation", "claimed")
        for worker, sid, old_state in zip(WORKERS, TEST_02_SCENES, prior_states):
            scene = self.scene(prior, sid)
            run_id = scene["claim"]["run_id"]
            run = self.run(prior, run_id)
            receipt = data[run_id]
            entry = receipt["scenes"][0]
            finished = scheduler[worker]
            require(receipt["run"] == run and entry["id"] == sid and entry["status"] == scene["status"] == old_state
                    and entry["attempts"] == scene["attempts"] and not entry["artifacts"] and not scene["artifacts"]
                    and not scene["review"] and finished["is_enabled"] is False and finished["status"] == "completed"
                    and parse_time(finished["started_at"]) <= parse_time(run["started_at"])
                    <= parse_time(receipt["reported_at"]) <= parse_time(finished["completed_at"]) <= parse_time(closed_at),
                    "Run, finished scheduler window, or no-output evidence differs")
            require(not any(self.root.glob(f"assets/originals/{sid}.*")), "Possible returned original requires reconciliation")
            call = receipt["image_call"]
            if worker == WORKERS[0]:
                attempt, = scene["attempts"]
                verify = receipt["publication"]["verification"]
                require(attempt["status"] == "needs_reconciliation" and run["generation_calls"] == 1
                        and receipt["scheduler"]["id"] == finished["run_id"]
                        and receipt["scheduler"]["task_id"] == finished["task_id"]
                        and verify["dispatch_id"] == attempt["dispatch_id"] and verify["scene_id"] == sid
                        and verify["run_id"] == run_id and verify["publication_verified"] is True
                        and call["reference_paths"] == scene["reference_paths"] and len(call["reference_paths"]) == 6
                        and call["outcome"] == "tool_input_validation_rejected" and call["invocations_attempted"] == 1
                        and call["error"] == "`referenced_image_paths` must contain at most 5 paths"
                        and all(call[k] is None for k in ("provider_request_id", "provider_render_started_at_utc",
                                                         "provider_render_ended_at_utc", "original"))
                        and receipt["publication"]["original_result"] is None
                        and parse_time(attempt["authorized_at"]) <= parse_time(call["image_tool_started_at_utc"])
                        <= parse_time(call["image_tool_responded_at_utc"]) <= parse_time(receipt["reported_at"]),
                        "Dispatch is not a conclusive pre-provider validation rejection")
                new_state = "validation_rejected"
                identity = {"attempt_id": attempt["id"], "dispatch_id": attempt["dispatch_id"],
                            "prior_attempt_state": attempt["status"], "new_attempt_state": new_state}
            else:
                require(not scene["attempts"] and run["generation_calls"] == call["observed_calls"] == 0
                        and receipt["result"] == "stopped_before_reservation" and call["returned_original"] is None
                        and receipt["scheduled_execution"]["task_id"] == finished["task_id"]
                        and receipt["publication"]["reservation"] is None
                        and receipt["publication"]["dispatch"] is None, "Claim may already have a reserved dispatch")
                new_state, identity = "claim_cancelled", {}
            outcomes.append({"scene_id": sid, "run_id": run_id, "scheduler_run_id": finished["run_id"],
                             "prior_scene_state": old_state, "new_scene_state": new_state,
                             "reserved_calls_retained": run["generation_calls"], **identity})
        return {"source_commit": head, "incident_commit": TEST_02_INCIDENT_HEAD, "closed_at": closed_at,
                "evidence": list(receipts.values()), "outcomes": outcomes, "budget_refunded": False}

    def apply_test02_closure(self, state, audit):
        for outcome in audit["outcomes"]:
            scene = self.scene(state, outcome["scene_id"])
            scene["status"] = outcome["new_scene_state"]
            scene["coverage_gap"] = "deferred_recovery_no_artwork"
            if "new_attempt_state" in outcome:
                scene["attempts"][0]["status"] = outcome["new_attempt_state"]
        state["parallel_batch"]["incident_closure"] = audit
        state["control"].update(stop_reason="parallel_test_incident_closed", paused_at=audit["closed_at"])

    def validate_test02_closure(self, state):
        audit = state["parallel_batch"].get("incident_closure")
        require(isinstance(audit, dict), "Missing incident closure audit")
        head = audit["source_commit"]
        require(re.fullmatch(r"[a-f0-9]{40}", head), "Invalid incident source SHA")
        git(self.root, "merge-base", "--is-ancestor", TEST_02_INCIDENT_HEAD, head)
        git(self.root, "merge-base", "--is-ancestor", head, "HEAD")
        prior = json.loads(git(self.root, "show", f"{head}:production/queue.json"))
        historical = json.loads(git(self.root, "show", f"{TEST_02_INCIDENT_HEAD}:production/queue.json"))
        require(prior == historical, "Source queue differs from the confirmed incident ledger")
        require(self.test02_closure(prior, head, audit["closed_at"]) == audit, "Incident audit differs from evidence")
        self.apply_test02_closure(prior, audit)
        require(all(state[k] == prior[k] for k in ("scenes", "runs", "control", "parallel_batch")),
                "Terminal Test 02 ledger changed")

    def resolve_test02(self, expected_head):
        with self.transaction(write=True) as state:
            head = self.require_checkpoint(state, expected_head)
            require(not state["parallel_batch"].get("incident_closure"), "Test 02 incident is already closed")
            audit = self.test02_closure(state, head, self.now())
            self.apply_test02_closure(state, audit)
            return audit

    def editorial_inputs(self, scene):
        items = [fingerprint(self.root, scene["brief_path"], "production/scenes"),
                 fingerprint(self.root, scene["prompt_path"], "production/prompts")]
        items.extend(fingerprint(self.root, path, "assets") for path in scene["reference_paths"])
        return items

    def check_editorial(self, scene):
        evidence = scene.get("editorial_review")
        require(isinstance(evidence, dict), f"Independent editorial review missing for {scene['id']}")
        current = fingerprint(self.root, evidence["path"], "production/editorial")
        require(current == evidence, "Independent editorial review changed")
        review = strict_json(self.root / current["path"])
        require(review["scene_id"] == scene["id"] and review["decision"] == "ready"
                and review["author"].strip() and review["reviewer"].strip()
                and review["author"].strip().casefold() != review["reviewer"].strip().casefold()
                and review["inputs"] == self.editorial_inputs(scene), "Missing independent review of exact editorial inputs")

    def prepare_scenes(self, state, batch_id, plan_file, reviewed):
        plan_path, _ = within(self.root, plan_file, "production/editorial")
        plan = strict_json(plan_path)
        count = 12 if batch_id == TEST_03 else 2
        require(plan["batch_id"] == batch_id and len(plan["scenes"]) == count,
                f"Plan must specify {count} scenes for the requested batch")
        prior_ids = {scene["id"] for scene in state["scenes"]}
        prior_sequences = {scene["production_sequence"] for scene in state["scenes"]}
        catalog = strict_json(self.root / "catalog/genesis-scene-plan.json")
        catalog_by_id = {entry["id"]: entry for entry in catalog["scenes"]}
        prepared = []
        if batch_id == TEST_03:
            require([item["id"] for item in plan["scenes"]] == TEST_03_SCENES, "Test 03 plan is out of canonical order")
            for file, key in (("artworks.json", "artworks"), ("recovered-candidates.json", "artifacts")):
                for item in strict_json(self.root / "catalog" / file)[key]:
                    prior_ids.update(value for value in (item.get("id"), item.get("scene_id")) if value)
                    require(not any(sid in item["path"] for sid in TEST_03_SCENES), "Planned Test 03 scene already has artwork")
        for item in plan["scenes"]:
            sid = item["id"]
            require(sid not in prior_ids and item["production_sequence"] not in prior_sequences,
                    "Cannot reuse a previous scene or sequence")
            prior_ids.add(sid)
            prior_sequences.add(item["production_sequence"])
            planned = catalog_by_id[sid]
            for name in ("chapter", "verse_start", "verse_end", "production_sequence", "title"):
                require(item[name] == planned[name], "Prepared scene differs from catalog")
            scene = {**item, "status": "pending", "ready_for_generation": True, "attempts": [],
                     "artifacts": [], "review": None}
            require(not any(key in item for key in ("claim", "attempts", "artifacts", "review", "reconciliation",
                                                    "status", "ready_for_generation", "blocked_reason", "coverage_gap")),
                    "Editorial plan contains worker state")
            self.reference_cap(scene)
            if batch_id == TEST_03:
                require(3 <= len(scene["reference_paths"]), "Test 03 requires 3–5 useful references")
                require(not any(self.root.glob(f"assets/originals/{sid}.*")), "Test 03 has an existing original")
                inputs = self.editorial_inputs(scene)
                require(item.get("draft_inputs") == inputs, "Draft input fingerprints differ")
            if reviewed:
                self.check_editorial(scene)
            prepared.append(scene)
        return prepared

    def check_plan(self, batch_id, plan_file):
        with self.transaction() as state:
            prepared = self.prepare_scenes(state, batch_id, plan_file, reviewed=False)
            return {"draft_valid": True, "scenes": [s["id"] for s in prepared], "generation_authorized": False}

    def rollover(self, prior_batch, batch_id, expected_head, plan_file):
        with self.transaction(write=True) as state:
            head = self.require_checkpoint(state, expected_head)
            require(state["parallel_batch"]["id"] == prior_batch, "Current batch identity differs")
            self.terminal_batch(state)
            archives = state.get("archived_batches", [])
            require(re.fullmatch(r"parallel-test-\d{2,}", batch_id)
                    and batch_id != prior_batch and not any(e["batch"]["id"] == batch_id for e in archives), "Invalid or reused new batch ID")
            if batch_id == TEST_03:
                require(prior_batch == "parallel-test-02" and state["parallel_batch"].get("incident_closure"),
                        "Test 03 requires terminal Test 02 incident closure")
            else:
                require(prior_batch not in {"parallel-test-02", TEST_03}, "No other successor batch has been authorized")
            prepared = self.prepare_scenes(state, batch_id, plan_file, reviewed=True)
            budget = len(prepared)
            if not archives or archives[-1]["batch"]["id"] != prior_batch:
                checkpoint = self.archive_batch(state, prior_batch, head)["source_commit"]
            else:
                checkpoint = archives[-1]["source_commit"]
            baseline = self.limits(state)["reserved_calls_total"]
            state["scenes"].extend(prepared)
            state["parallel_batch"] = {"id": batch_id, "rollover_source": checkpoint, "workers": WORKERS,
                                       "baseline_calls": baseline, "max_new_calls": budget, "assignments": {}}
            state["control"] = {"enabled": False, "mode": "parallel_test", "stop_reason": "awaiting_arm",
                                "allowed_scene_ids": [s["id"] for s in prepared],
                                "max_generation_calls_total": baseline + budget, "max_generation_calls_per_run": 6 if batch_id == TEST_03 else 1,
                                "max_generation_calls_per_day": baseline + budget, "daily_timezone": "America/Boise",
                                "stop_after_pilot": False}
            return {"source_commit": head, "archived_source": checkpoint,
                    "batch": state["parallel_batch"], "limits": self.limits(state)}

    def arm_batch(self, batch_id, expected_head):
        with self.transaction(write=True) as state:
            head = self.require_checkpoint(state, expected_head)
            control, batch = state["control"], state["parallel_batch"]
            require(batch["id"] == batch_id and control.get("stop_reason") == "awaiting_arm"
                    and not control["enabled"] and not batch["assignments"] and batch.get("rollover_source"),
                    "Only the explicit prepared, paused batch may be armed")
            require(all(s["status"] in {"pending", "accepted", "needs_revision"} | CLOSED_GAPS for s in state["scenes"]),
                    "Unfinished work blocks arming")
            for sid in control["allowed_scene_ids"]:
                scene = self.scene(state, sid)
                require(self.parallel_ready(state, scene), "Scene is not ready")
                self.check_editorial(scene)
                self.reference_cap(scene)
            limits = self.limits(state)
            require(min(limits["remaining_total"], limits["remaining_today"]) >= batch["max_new_calls"],
                    "Full finite batch allowance must be available")
            control["enabled"] = True
            del control["stop_reason"]
            batch["armed_from"] = head
            batch["armed_at"] = self.now()
            return {"armed": batch_id, "source_commit": head, "limits": limits}

    def parallel_ready(self, state, scene):
        return (scene["status"] == "pending" and scene["id"] in state["control"]["allowed_scene_ids"]
                and scene.get("ready_for_generation") is True and not scene.get("blocked_reason"))

    def parallel_owner(self, state, run_id, scene):
        if state["control"].get("mode") != "parallel_test":
            return
        claim = scene.get("claim", {})
        worker = claim.get("worker")
        assignment = next((a for a in self.slot(state["parallel_batch"], worker) if a["scene_id"] == scene["id"]), {})
        correction = state["parallel_batch"].get("correction")
        if correction and run_id == correction["new_run_id"]:
            assignment = correction["assignment"]
        require(assignment.get("scene_id") == scene["id"] and assignment.get("run_id") == run_id
                and assignment.get("id") == claim.get("assignment_id"),
                "Run is not the assigned worker owner")

    def assign_workers(self):
        with self.transaction(write=True) as state:
            control = state["control"]
            require(control.get("mode") == "parallel_test" and control["enabled"],
                    "Parallel production is not enabled")
            require(not any(s["status"] == "needs_reconciliation" for s in state["scenes"]),
                    "Reconciliation required before assigning more work")
            published = self.publication_checker(self.root, state["repository"])
            batch = state["parallel_batch"]
            assignments = batch["assignments"]
            assigned_ids = {a["scene_id"] for a in self.assignments(batch)}
            candidates = sorted((s for s in state["scenes"] if self.parallel_ready(state, s)
                                 and s["id"] not in assigned_ids),
                                key=lambda s: (s["production_sequence"], s["id"]))
            limits = self.limits(state)
            # Unspent assignments also occupy a slot; don't over-assign against remaining budget.
            held = sum(not self.scene(state, a["scene_id"])["attempts"] for a in self.assignments(batch))
            available = max(0, min(limits["remaining_total"], limits["remaining_today"]) - held)
            if batch.get("rollover_source") and not assignments:
                require(len(candidates) == available == batch["max_new_calls"], "Both worker slots must be assignable together")
            created = {}
            for worker in batch["workers"]:
                if worker in assignments or not candidates or available <= 0:
                    continue
                width = 6 if batch["id"] == TEST_03 else 1
                slot = [{"id": uuid.uuid4().hex, "batch_id": batch["id"], "scene_id": scene["id"],
                         "run_id": None, "assigned_at": self.now(), "source_commit": published}
                        for scene in candidates[:width]]
                del candidates[:width]
                assignments[worker] = slot if width > 1 else slot[0]
                created[worker] = assignments[worker]
                available -= width
            return {"created": created, "assignments": assignments, "source_commit": published,
                    "instruction": "Publish by expected-head update; no image call is authorized."}

    def test03_reference_cap(self, evidence):
        contract = evidence.get("current_contract")
        require(isinstance(contract, dict) and contract.get("parameter") == "referenced_image_paths"
                and contract.get("ordered_local_paths_permitted") is True
                and isinstance(contract.get("observation"), str) and contract["observation"].strip(),
                "Verify ordered local-path support and record the current contract")
        require("reference_limit" in evidence, "Record the declared local limit or null")
        declared = evidence["reference_limit"]
        require(declared is None or (type(declared) is int and declared > 0),
                "Invalid current local-path limit")
        provenance = evidence.get("historical_receipt")
        require(provenance == LOCAL_LIMIT_RECEIPT, "Missing or mismatched validator receipt")
        require(fingerprint(self.root, provenance)["sha256"] == TEST_02_EVIDENCE[LOCAL_LIMIT_RUN],
                "Historical validator receipt changed")
        call = strict_json(self.root / provenance)["image_call"]
        require(call["tool"] == evidence["tool"] and call["outcome"] == "tool_input_validation_rejected"
                and call["error"] == "`referenced_image_paths` must contain at most 5 paths",
                "Historical local-path validator does not match")
        return min(TEST_03_PROJECT_CAP, declared) if declared is not None else TEST_03_PROJECT_CAP

    def preflight(self, scene, capability_file, test03=False):
        self.reference_cap(scene)
        if capability_file is None:
            return
        evidence = strict_json(Path(capability_file))
        require(evidence["access"] == "available" and evidence["tool"] == "image_gen__imagegen"
                and evidence["original_access"] in {"local_file", "data_url"},
                "Native tool access or exact original preservation is blocked or unknown")
        if test03:
            maximum = self.test03_reference_cap(evidence)
        else:
            maximum = evidence["reference_limit"]
            require(type(maximum) is int and 1 <= maximum <= MAX_NATIVE_REFS, "Unverified native reference limit")
        self.reference_cap(scene, maximum)
        params = evidence["parameters"]
        require(isinstance(params, dict) and set(params) == {"referenced_image_paths", "prompt", "transparent_background"}
                and params["transparent_background"] is False, "Unsupported native image parameters")
        expected_paths = [str(within(self.root, path, "assets")[0]) for path in scene["reference_paths"]]
        require(params["referenced_image_paths"] == expected_paths
                and params["prompt"] == (self.root / scene["prompt_path"]).read_text(encoding="utf-8")
                and evidence["inputs"] == self.editorial_inputs(scene), "Preflight differs from the exact reviewed inputs")
        for path in expected_paths:
            image_info(Path(path))
        scratch = Path(evidence["scratch_directory"]).resolve(strict=True)
        require(scratch.is_dir() and not scratch.is_relative_to(self.root), "Use writable original staging outside the checkout")
        if test03:
            fixture = evidence.get("transport_fixture")
            require(isinstance(fixture, str) and fixture, "Require the original transport fixture readback")
            staged = Path(fixture).resolve()
            require(staged.is_relative_to(scratch) and not staged.is_relative_to(self.root)
                    and staged.is_file() and staged.read_bytes() == Path(expected_paths[0]).read_bytes(),
                    "Original transport fixture differs from the first approved reference")
        with tempfile.TemporaryFile(dir=scratch) as probe:
            probe.write(b"preservation probe")
            probe.seek(0)
            require(probe.read() == b"preservation probe", "Original staging readback failed")

    def pilot_inputs(self, scene):
        brief, prompt = text_paths(scene)
        return [fingerprint(self.root, brief), fingerprint(self.root, prompt), *self.editorial_inputs(scene)]

    def check_pilot_review(self, scene, receipt):
        path = f"production/editorial/{scene['id']}-text-v1-review.json"
        require(receipt == fingerprint(self.root, path), "Pilot attestation changed")
        review = strict_json(self.root / path)
        require(review.get("decision") == "ready" and review.get("reviewer") == PILOT_REVIEWER
                and review.get("scene_id") == scene["id"] and review.get("inputs") == self.pilot_inputs(scene)
                and review.get("findings", "").strip(), "Missing independent review of exact pilot inputs")

    def activate_text_pilot(self, expected_head):
        with self.transaction(write=True) as state:
            self.require_checkpoint(state, expected_head)
            batch = state["parallel_batch"]
            pilot = batch.get("text_only_pilot")
            require(batch["id"] == TEST_03 and pilot == {"version": 1, "reviews": {}}
                    and not state["control"]["enabled"]
                    and state["control"].get("stop_reason") == "text_only_editorial_review"
                    and all(a["run_id"] is None for a in self.assignments(batch)),
                    "Only the unspent pilot awaiting editorial review can activate")
            for sid in PILOT_SCENES:
                receipt = fingerprint(self.root, f"production/editorial/{sid}-text-v1-review.json")
                self.check_pilot_review(self.scene(state, sid), receipt)
                pilot["reviews"][sid] = receipt
            state["control"]["enabled"] = True
            del state["control"]["stop_reason"]
            return pilot

    def check_continuation_review(self, scene, receipt):
        sid = scene["id"]
        brief, prompt = text_paths(scene, True)
        spec = f"art-direction/scenes/{sid}/v1.json"
        path = f"production/editorial/{sid}-continuation-v1-review.json"
        require(receipt == fingerprint(self.root, path), "Continuation review bytes changed")
        review = strict_json(self.root / path)
        inputs = [fingerprint(self.root, p) for p in (brief, prompt, spec)]
        require(review.get("scene_id") == sid and review.get("decision") == "ready"
                and review.get("reviewer") == PILOT_REVIEWER and review.get("author") == "000003"
                and re.fullmatch(r"[0-9a-f]{40}", review.get("author_commit", ""))
                and review.get("findings", "").strip() and review.get("inputs") == inputs,
                "Independent decision required for exact brief, prompt and spec")
        record = strict_json(self.root / spec)
        require(record["scene_id"] == sid and record["production_sequence"] == scene["production_sequence"]
                and record["candidate_prompt"] == inputs[1] and record["source_brief"] == inputs[0],
                "Scene specification differs from reviewed inputs")
        pins = record["profile_fingerprints"]
        profiles = {record["style_profile"], *(c["profile"] for c in record["cast"]),
                    *(s["profile"] for s in record["subjects"])}
        require({pin["path"] for pin in pins} == profiles
                and all(fingerprint(self.root, pin["path"], "art-direction") == pin for pin in pins),
                "Reviewed profile bytes changed")
        require(record["editorial_references"] == [fingerprint(self.root, p, "assets") for p in scene["reference_paths"]],
                "Editorial reference bytes changed")

    def validate_text_continuation(self, state, event):
        require(set(event["reviews"]) == set(CONTINUATION_SCENES), "Exactly ten continuation reviews required")
        source = event["source_commit"]
        require(re.fullmatch(r"[0-9a-f]{40}", source), "Invalid activation checkpoint")
        git(self.root, "merge-base", "--is-ancestor", source, "HEAD")
        before = json.loads(git(self.root, "show", f"{source}:production/queue.json"))
        self.check_continuation_origin(before)
        require(before["parallel_batch"]["text_only_pilot"] == state["parallel_batch"]["text_only_pilot"]
                and all(self.scene(before, sid) == self.scene(state, sid) for sid in PILOT_SCENES),
                "Accepted pilot history changed")
        for sid, receipt in event["reviews"].items():
            self.check_continuation_review(self.scene(state, sid), receipt)

    def check_continuation_origin(self, state):
        batch = state["parallel_batch"]
        require(batch["id"] == TEST_03 and "text_continuation" not in batch
                and state["control"].get("stop_reason") == "parallel_test_partial"
                and sum(len(s["attempts"]) for s in state["scenes"]) == 8
                and all(self.scene(state, sid)["status"] == "accepted" for sid in PILOT_SCENES)
                and all(self.scene(state, sid)["status"] == "pending" for sid in CONTINUATION_SCENES),
                "Expected the paused Test 03 checkpoint with ten unused assignments")
        self.terminal_batch(state)

    def activate_text_continuation(self, expected_head):
        with self.transaction(write=True) as state:
            head = self.require_checkpoint(state, expected_head)
            self.check_continuation_origin(state)
            reviews = {sid: fingerprint(self.root, f"production/editorial/{sid}-continuation-v1-review.json")
                       for sid in CONTINUATION_SCENES}
            for sid, receipt in reviews.items():
                self.check_continuation_review(self.scene(state, sid), receipt)
                review = strict_json(self.root / receipt["path"])
                paths = [item["path"] for item in review["inputs"]]
                require(git(self.root, "ls-tree", "-r", head, "--", *paths)
                        == git(self.root, "ls-tree", "-r", review["author_commit"], "--", *paths),
                        "Published input blobs differ from the reviewed author commit")
            event = {"source_commit": head, "reviews": reviews, "activated_at": self.now()}
            state["parallel_batch"]["text_continuation"] = event
            state["control"]["enabled"] = True
            for key in ("stop_reason", "stop_detail", "stop_source", "paused_at"):
                state["control"].pop(key, None)
            return event

    def correction_inputs(self):
        paths = [CORRECTION_BRIEF, CORRECTION_PROMPT, CORRECTION_SPEC]
        pins = [fingerprint(self.root, path) for path in paths]
        for path in paths:
            reviewed_blob = git(self.root, "rev-parse", f"{CORRECTION_BASE}:{path}")
            require(git(self.root, "hash-object", "--no-filters", path) == reviewed_blob,
                    "Corrected brief, prompt or specification differs from the reviewed bytes")
        spec = strict_json(self.root / CORRECTION_SPEC)
        for item in [*spec["profile_fingerprints"], *spec["editorial_references"]]:
            require(fingerprint(self.root, item["path"]) == item, "Corrected scene dependencies changed")
        return pins

    def check_unused_correction_output(self):
        require(not (self.root / CORRECTION_NOTES).exists() and not (self.root / CORRECTION_NOTES).is_symlink(),
                "Correction review destination already exists")
        require(not list((self.root / "assets/originals").glob(Path(CORRECTION_ORIGINAL).name + ".*")),
                "A correction output already exists; reconcile before dispatch")

    def correction_origin(self, state, run_id):
        batch = state["parallel_batch"]
        require(batch["id"] == TEST_03 and batch.get("text_continuation") and "correction" not in batch
                and state["control"]["max_generation_calls_total"] == 18 and batch["max_new_calls"] == 12
                and (state["control"]["enabled"] or state["control"].get("stop_reason") == "parallel_test_needs_revision"
                     or (state["control"].get("stop_reason") in {RETIREMENT_PAUSE, RECOVERY_PAUSE}
                         and batch.get("retired_dispatch")))
                and not any(a["batch"]["id"] == TEST_03 for a in state.get("archived_batches", [])),
                "Expected active or review-paused, unarchived Test 03")
        prior = self.scene(state, CORRECTION_SCENE)
        reference = json.loads(git(self.root, "show", CORRECTION_BASE + ":production/queue.json"))
        require(prior == self.scene(reference, CORRECTION_SCENE), "First attempt or decision differs")
        claimed = {a["id"] for a in self.slot(batch, "000004") if a["run_id"]}
        require(all(e["assignment_id"] in claimed for e in batch.get("continuations", []) if e["worker"] == "000004")
                and not any(s["status"] in {"claimed", "generating", "needs_reconciliation"} for s in state["scenes"]),
                "An invocation is outstanding or an attempt is unresolved")
        require(re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_.-]{0,100}", run_id or "")
                and not any(r["id"] == run_id for r in state["runs"])
                and not any(e["new_run_id"] == run_id for e in batch.get("continuations", [])), "Use a fresh correction run")
        return prior

    def arm_correction(self, run_id, expected_head):
        with self.transaction(write=True) as state:
            head = self.require_checkpoint(state, expected_head)
            git(self.root, "merge-base", "--is-ancestor", CORRECTION_BASE, head)
            prior = self.correction_origin(state, run_id)
            self.check_unused_correction_output()
            assignment = {"id": uuid.uuid5(uuid.NAMESPACE_URL, head + "/VBG-000010/2").hex,
                          "scene_id": CORRECTION_SCENE, "source_commit": head, "run_id": None}
            event = {"assignment": assignment, "new_run_id": run_id, "worker": "000004",
                     "authority": CORRECTION_AUTHORITY, "editorial_review": CORRECTION_REVIEW,
                     "inputs": self.correction_inputs(), "prior_review": prior["review"],
                     "prior_claim": prior["claim"], "armed_at": self.now()}
            state["parallel_batch"].update(correction=event, max_new_calls=13)
            state["control"].update(enabled=True, max_generation_calls_total=19)
            for key in ("paused_at", "stop_reason"):
                state["control"].pop(key, None)
            return event

    def validate_correction(self, state, event):
        assignment = event["assignment"]
        source = assignment["source_commit"]
        git(self.root, "merge-base", "--is-ancestor", CORRECTION_BASE, source)
        git(self.root, "merge-base", "--is-ancestor", source, "HEAD")
        before = json.loads(git(self.root, "show", source + ":production/queue.json"))
        prior = self.correction_origin(before, event["new_run_id"])
        require(event["authority"] == CORRECTION_AUTHORITY and event["editorial_review"] == CORRECTION_REVIEW
                and event["inputs"] == self.correction_inputs() and event["worker"] == "000004"
                and assignment["scene_id"] == CORRECTION_SCENE
                and assignment["id"] == uuid.uuid5(uuid.NAMESPACE_URL, source + "/VBG-000010/2").hex
                and event["prior_claim"] == prior["claim"] and event["prior_review"] == prior["review"],
                "Invalid single-correction authorization")
        parse_time(event["armed_at"])
        scene = self.scene(state, CORRECTION_SCENE)
        require(scene["attempts"][:1] == prior["attempts"] and scene["artifacts"][:1] == prior["artifacts"]
                and self.run(state, prior["claim"]["run_id"]) == self.run(before, prior["claim"]["run_id"]),
                "First attempt, original or original run changed")
        for item in [prior["artifacts"][0], prior["review"]["notes"]]:
            require(fingerprint(self.root, item["path"]) == {k: item[k] for k in ("path", "bytes", "sha256")},
                    "First original or review notes changed")
        rid = assignment["run_id"]
        if rid is None:
            require(scene == prior and not any(r["id"] == event["new_run_id"] for r in state["runs"]),
                    "Unclaimed correction already has work")
            return
        require(rid == event["new_run_id"] and self.run(state, rid).get("worker") == event["worker"]
                and scene["claim"]["worker"] == event["worker"] and scene["claim"]["run_id"] == rid
                and scene["claim"]["assignment_id"] == assignment["id"], "Correction ownership mismatch")
        second = scene["attempts"][1:]
        artifacts = scene["artifacts"][1:]
        require(len(second) <= 1 and len(artifacts) <= 1, "Only one correction attempt and output allowed")
        if second:
            attempt = second[0]
            require(attempt["run_id"] == rid and attempt["prompt"] == event["inputs"][1]
                    and attempt["inputs"] == [event["inputs"][0], event["inputs"][2]]
                    and attempt["editorial_review"] == CORRECTION_REVIEW, "Incorrect correction inputs or owner")
        if artifacts:
            art = artifacts[0]
            require(second and second[0]["status"] == "saved" and art["attempt_id"] == second[0]["id"]
                    and art["path"] in {CORRECTION_ORIGINAL + ext for ext in (".jpg", ".png")},
                    "Correction original path or identity differs")
        if scene["status"] in {"generated", "accepted", "needs_revision"}:
            require(bool(artifacts), "Correction requires its own saved original")
        if scene.get("review"):
            review = scene["review"]
            require(artifacts and review["image_sha256"] == artifacts[0]["sha256"]
                    and review["notes"]["path"] == CORRECTION_NOTES and review["reviewer"].startswith("000006/"),
                    "Correction requires separate independent review")

    def text_preflight(self, scene, capability_file, continuation=False, correction=False):
        if correction:
            self.check_unused_correction_output()
        prompt = CORRECTION_PROMPT if correction else text_paths(scene, continuation)[1]
        return text_only_preflight(self.root, prompt, capability_file)

    def worker_preflight(self, state, scene, capability_file):
        if "text_only_pilot" in state["parallel_batch"]:
            batch = state["parallel_batch"]
            correction = scene["id"] == CORRECTION_SCENE and batch.get("correction")
            return self.text_preflight(scene, capability_file, "text_continuation" in batch, correction)
        self.reference_cap(scene)
        if state["parallel_batch"]["id"] == TEST_03:
            require(capability_file is not None, "Test 03 requires a current native-tool preflight before proceeding")
        if state["parallel_batch"].get("rollover_source"):
            self.check_editorial(scene)
        self.preflight(scene, capability_file, test03=state["parallel_batch"]["id"] == TEST_03)

    def release_evidence(self):
        scheduler = strict_json(self.root / SCHEDULER_PROOF)["b"]
        require(scheduler["schedule_status"] == "finished" and scheduler["enabled"] is False
                and scheduler["run"]["recorded_status"] == "completed" and scheduler["run"]["completed_at"],
                "Former owner must have completed")
        scene_receipt = f"production/runs/{RELEASE_RUN}-vbg-000015.json"
        run_receipt = f"production/runs/{RELEASE_RUN}.json"
        hashes = {SCHEDULER_PROOF: SCHEDULER_HASH,
                  scene_receipt: "81e691415f42c60d38db08e54304a8a801439883f361cc5115fa4fbee47fb29a",
                  run_receipt: "f3475d540623624194ebeb396f8c9161654309841a466c00699ebddb752ee945"}
        require(all(fingerprint(self.root, path)["sha256"] == digest for path, digest in hashes.items()),
                "Incident evidence fingerprint mismatch")
        receipt = strict_json(self.root / scene_receipt)
        require(scheduler["run"]["id"] == receipt["scheduler"]["run_id"]
                and scheduler["task"] == receipt["scheduler"]["task_id"]
                and receipt["native_tool"]["observed_calls"] == 0
                and receipt["observed_tool_outcome"] == "not_invoked", "Scheduler and scene receipts differ")
        return hashes

    def release_history(self, source):
        require(re.fullmatch(r"[0-9a-f]{40}", source), "Invalid release source")
        git(self.root, "merge-base", "--is-ancestor", CONFLICT_HEAD, source)
        git(self.root, "merge-base", "--is-ancestor", source, "HEAD")
        path = ":production/queue.json"
        require(git(self.root, "rev-parse", source + path) == git(self.root, "rev-parse", CONFLICT_HEAD + path),
                "Release requires the exact incident queue")
        before = json.loads(git(self.root, "show", source + path))
        assignment = self.slot(before["parallel_batch"], "000005")[0]
        scene = self.scene(before, assignment["scene_id"])
        run = self.run(before, RELEASE_RUN)
        require(scene["status"] == "claimed" and scene["claim"]["run_id"] == assignment["run_id"] == RELEASE_RUN
                and not scene["attempts"] and not scene["artifacts"] and not scene.get("reconciliation")
                and run["generation_calls"] == 0, "Claim has an attempt or uncertain ownership")
        return {"source_commit": source, "assignment": assignment, "claim": scene["claim"], "run": run,
                "replacement_id": uuid.uuid5(uuid.NAMESPACE_URL, source + "/" + assignment["id"]).hex,
                "evidence": self.release_evidence(), "budget_refunded": False}

    def validate_release(self, state, event):
        require(event == self.release_history(event["source_commit"]), "Release ledger changed")
        replacement = self.slot(state["parallel_batch"], "000005")[0]
        require(self.run(state, RELEASE_RUN) == event["run"]
                and replacement["id"] == event["replacement_id"]
                and replacement["run_id"] != RELEASE_RUN
                and all(a["id"] != event["assignment"]["id"] for a in self.assignments(state["parallel_batch"])),
                "Retired assignment or run was reused")

    def release_test03_claim(self, expected_head):
        with self.transaction(write=True) as state:
            head = self.require_checkpoint(state, expected_head)
            event = self.release_history(head)
            scene = self.scene(state, event["assignment"]["scene_id"])
            require(not list((self.root / "assets/originals").glob(scene["id"] + ".*")),
                    "An original already exists")
            batch = state["parallel_batch"]
            batch["claim_release"] = event
            batch["assignments"]["000005"][0] = {**event["assignment"], "id": event["replacement_id"],
                                                  "source_commit": head, "assigned_at": self.now(), "run_id": None}
            scene.pop("claim")
            scene["status"] = "pending"
            return event

    def retirement_origin(self, source):
        require(re.fullmatch(r"[0-9a-f]{40}", source), "Invalid retirement checkpoint")
        git(self.root, "merge-base", "--is-ancestor", RETIREMENT_BASE, source)
        git(self.root, "merge-base", "--is-ancestor", source, "HEAD")
        before = json.loads(git(self.root, "show", source + ":production/queue.json"))
        checkpoint = json.loads(git(self.root, "show", RETIREMENT_BASE + ":production/queue.json"))
        prior = self.scene(before, RETIRED_SCENE)
        require(before["control"] == checkpoint["control"] and before["parallel_batch"] == checkpoint["parallel_batch"]
                and before["runs"] == checkpoint["runs"] and before["archived_batches"] == checkpoint["archived_batches"]
                and prior == self.scene(checkpoint, RETIRED_SCENE)
                and not any(s["status"] in {"claimed", "generating", "needs_reconciliation"}
                            for s in before["scenes"] if s["id"] != RETIRED_SCENE),
                "Expected the single paused Test 03 dispatch and its original ownership")
        paths = [RETIREMENT_RECEIPT + suffix for suffix in ("-vbg-000012.json", ".json", "-publication-readback.json")]
        for path in paths:
            require(git(self.root, "rev-parse", RETIREMENT_BASE + ":" + path)
                    == git(self.root, "hash-object", "--no-filters", path), "Worker stop evidence changed")
        proof = fingerprint(self.root, RETIREMENT_PROOF)
        require(proof["sha256"] == RETIREMENT_PROOF_SHA and
                git(self.root, "rev-parse", source + ":" + RETIREMENT_PROOF)
                == git(self.root, "hash-object", "--no-filters", RETIREMENT_PROOF),
                "Matching terminal scheduler result must already be published")
        require(not list((self.root / "assets/originals").glob(RETIRED_SCENE + ".*")),
                "Possible first-dispatch original exists; stop for reconciliation")
        return before, prior, [fingerprint(self.root, path) for path in paths] + [proof]

    def retirement_evidence(self, source):
        before, prior, receipts = self.retirement_origin(source)
        attempt, = prior["attempts"]
        record = {"source_commit": source, "evidence": receipts, "scene_id": RETIRED_SCENE,
                  "run_id": RETIRED_RUN, "attempt_id": attempt["id"], "dispatch_id": attempt["dispatch_id"],
                  "original_claim": prior["claim"], "original_stop": prior["reconciliation"],
                  "reserved_calls_retained": 1, "worker_reported_native_calls": 0,
                  "historical_provider_outcome": "unknown"}
        return before, prior, record

    def validate_retirement(self, state, event):
        before, prior, record = self.retirement_evidence(event["source_commit"])
        require(event == record and state["parallel_batch"]["id"] == TEST_03
                and self.run(state, RETIRED_RUN) == self.run(before, RETIRED_RUN),
                "Retired dispatch, spent reservation or batch changed")
        historical_attempt = {**prior["attempts"][0], "status": RETIRED}
        scene = self.scene(state, RETIRED_SCENE)
        require(scene["attempts"] == [historical_attempt] and scene["claim"] == record["original_claim"]
                and scene["reconciliation"] == record["original_stop"] and scene["status"] == RETIRED
                and scene["review"] is None and not scene["artifacts"], "Retired dispatch or its evidence changed")

    def retire_000012(self, expected_head):
        with self.transaction(write=True) as state:
            head = self.require_checkpoint(state, expected_head)
            before, _, record = self.retirement_evidence(head)
            require(state == before, "Local retirement source differs from the published queue")
            require(not list((self.root / "assets/originals").glob(RETIRED_SCENE + "*")),
                    "Another candidate original exists; reconcile before retirement")
            state["parallel_batch"]["retired_dispatch"] = record
            scene = self.scene(state, RETIRED_SCENE)
            scene["status"] = scene["attempts"][0]["status"] = RETIRED
            state["control"]["stop_reason"] = RETIREMENT_PAUSE
            return record

    @staticmethod
    def may_resume_test03(state):
        control = state["control"]
        return control["enabled"] or (control.get("stop_reason") == RETIREMENT_PAUSE
                                     and bool(state["parallel_batch"].get("retired_dispatch")))

    def resume_worker(self, worker, run_id, expected_head, reason):
        require(len(reason.strip()) >= 20, "Record the concrete reason for a fresh invocation")
        require(re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_.-]{0,100}", run_id or ""), "Invalid new run ID")
        with self.transaction(write=True) as state:
            head = self.require_checkpoint(state, expected_head)
            batch = state["parallel_batch"]
            require(batch["id"] == TEST_03 and self.may_resume_test03(state)
                    and not any(s["status"] == "needs_reconciliation" for s in state["scenes"]),
                    "Only the active, healthy finite batch may resume unstarted work")
            correction = batch.get("correction")
            if correction:
                require(run_id != correction["new_run_id"], "Correction run ID is reserved")
                if worker == correction["worker"]:
                    require(len(self.scene(state, CORRECTION_SCENE)["artifacts"]) == 2,
                            "Publish the outstanding correction before resuming this slot")
            slot = self.slot(batch, worker)
            completed = [a for a in slot if a["run_id"] is not None]
            pending = next((a for a in slot if a["run_id"] is None), None)
            require(completed and pending
                    and all(self.scene(state, a["scene_id"])["status"] in SLOT_FINISHED
                            for a in completed), "Slot lacks safely unstarted work or already has in-flight work")
            require(not any(r["id"] == run_id for r in state["runs"]), "Use a new run ID")
            event = {"worker": worker, "assignment_id": pending["id"], "new_run_id": run_id,
                     "source_commit": head, "recorded_at": self.now(), "reason": reason}
            if not state["control"]["enabled"]:
                state["control"]["enabled"] = True
                del state["control"]["stop_reason"], state["control"]["paused_at"]
            batch.setdefault("continuations", []).append(event)
            return event

    def finish_partial(self, batch_id, expected_head, reason):
        require(batch_id == TEST_03 and len(reason.strip()) >= 20, "Provide the finite Test 03 stop reason")
        with self.transaction(write=True) as state:
            head = self.require_checkpoint(state, expected_head)
            control = state["control"]
            require(state["parallel_batch"]["id"] == batch_id
                    and (control["enabled"] or control.get("stop_reason") == "reconciliation_required"),
                    "Only the current finite test may close partially")
            state["control"].update(enabled=False, stop_reason="parallel_test_partial",
                                    paused_at=self.now(), stop_detail=reason, stop_source=head)
            self.terminal_batch(state)
            return {"closed": batch_id, "source_commit": head, "production_enabled": False, "reason": reason}

    def claim_worker(self, worker, assignment_id, run_id, kind, capability_file=None):
        require(kind in KINDS and re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_.-]{0,100}", run_id or ""),
                "Invalid run identity or kind")
        with self.transaction(write=True) as state:
            control = state["control"]
            require(control.get("mode") == "parallel_test" and control["enabled"],
                    "Parallel production is not enabled")
            require(not any(s["status"] == "needs_reconciliation" for s in state["scenes"]),
                    "Reconciliation required before claiming more work")
            batch = state["parallel_batch"]
            slot = self.slot(batch, worker)
            a = next((entry for entry in slot if entry["run_id"] is None), {})
            correction = batch.get("correction")
            is_correction = correction and assignment_id == correction["assignment"]["id"]
            if is_correction:
                require(worker == correction["worker"] and run_id == correction["new_run_id"]
                        and correction["assignment"]["run_id"] is None, "Correction is owned or belongs to another invocation")
                a = correction["assignment"]
            elif correction and worker == correction["worker"]:
                require(len(self.scene(state, CORRECTION_SCENE)["artifacts"]) == 2,
                        "Correction has priority in this slot")
            require(a.get("id") == assignment_id, "No matching next unused assignment for this worker")
            scene = self.scene(state, a["scene_id"])
            require(is_correction or self.parallel_ready(state, scene), "Assigned scene is no longer ready")
            previous = [entry for entry in slot if entry["run_id"] is not None]
            existing = next((run for run in state["runs"] if run["id"] == run_id), None)
            if batch["id"] == TEST_03 and previous and not is_correction:
                last = self.scene(state, previous[-1]["scene_id"])
                require(last["status"] in SLOT_FINISHED,
                        "Publish the prior exact original before claiming another scene")
                if last["status"] != RETIRED:
                    artifact = last["artifacts"][0]
                    require(fingerprint(self.root, artifact["path"], "assets")
                            == {key: artifact[key] for key in ("path", "bytes", "sha256")}, "Prior original readback differs")
                resumed = next((event for event in batch.get("continuations", [])
                                if event["assignment_id"] == assignment_id), None)
                if resumed:
                    require(existing is None and run_id == resumed["new_run_id"], "Use the approved new invocation ID")
                else:
                    require(existing and previous[-1]["run_id"] == run_id and existing["kind"] == kind,
                            "Only the current invocation or an audited new invocation may advance")
            else:
                require(existing is None, "Run ID already exists")
            self.worker_preflight(state, scene, capability_file)
            limits = self.limits(state, run_id)
            require(min(limits["remaining_total"], limits["remaining_today"], limits["remaining_run"]) > 0,
                    "Generation-call budget exhausted")
            published = self.publication_checker(self.root, state["repository"])
            now = self.now()
            if is_correction:
                scene["review"] = None
            a["run_id"] = run_id
            scene["status"] = "claimed"
            scene["claim"] = {"run_id": run_id, "worker": worker, "assignment_id": assignment_id,
                              "claimed_at": now, "assignment_publication_commit": published}
            if existing:
                existing["scene_ids"].append(scene["id"])
            else:
                state["runs"].append({"id": run_id, "kind": kind, "started_at": now, "generation_calls": 0,
                                      "scene_ids": [scene["id"]], "worker": worker, "assignment_id": assignment_id,
                                      "batch_id": batch["id"], "usage": {"status": "unavailable", "value": None}})
            return {"run_id": run_id, "claimed": [scene["id"]], "assignment_id": assignment_id,
                    "instruction": "Publish the claim before beginning its one attempt."}

    def verify_dispatch(self, run_id, scene_id, dispatch_id, capability_file=None):
        """Read-only check of a newly published intent, not a replay or fresh authorization."""
        with self.transaction() as state:
            control = state["control"]
            scene = self.scene(state, scene_id)
            require(control.get("mode") == "parallel_test" and control["enabled"]
                    and scene_id in control["allowed_scene_ids"], "Parallel production is paused or not allowed")
            require(not any(s["status"] == "needs_reconciliation" for s in state["scenes"]),
                    "Reconciliation required")
            self.parallel_owner(state, run_id, scene)
            require(scene["status"] == "generating" and scene.get("claim", {}).get("run_id") == run_id,
                    "No matching in-flight scene")
            self.worker_preflight(state, scene, capability_file)
            attempt = scene["attempts"][-1]
            require(attempt["status"] == "dispatched" and attempt["dispatch_id"] == dispatch_id
                    and attempt["run_id"] == run_id, "Dispatch identity mismatch")
            require(attempt["control_snapshot"] == {"repository": state["repository"], "mode": control["mode"]},
                    "Control mode changed")
            limits = self.limits(state, run_id)
            zone = ZoneInfo(control["daily_timezone"])
            require(parse_time(attempt["authorized_at"]).astimezone(zone).date() == parse_time(self.now()).astimezone(zone).date(),
                    "Dispatch is from a different budget day; reconcile")
            require(limits["reserved_calls_total"] <= control["max_generation_calls_total"]
                    and limits["reserved_calls_today"] <= control["max_generation_calls_per_day"]
                    and limits["reserved_calls_run"] <= control["max_generation_calls_per_run"],
                    "Generation limits tightened")
            for item in [attempt["prompt"], *attempt["inputs"]]:
                require(fingerprint(self.root, item["path"]) == item, "Generation inputs changed")
            published = self.publication_checker(self.root, state["repository"])
            return {"publication_verified": True, "published_commit": published,
                    "dispatch_id": dispatch_id, "scene_id": scene_id, "run_id": run_id,
                    "instruction": "Only the uninterrupted worker that just published this intent may make its one call; never replay it."}

    def next_jobs(self, state, count=1):
        pending = sorted((scene for scene in state["scenes"] if scene["status"] == "pending"),
                         key=lambda item: (item.get("priority", 999), item["id"]))
        allowed = set(state["control"]["allowed_scene_ids"])
        limits = self.limits(state)
        reason = None
        if not state["control"]["enabled"]:
            reason = state["control"].get("stop_reason", "production_disabled")
        elif any(scene["status"] == "needs_reconciliation" for scene in state["scenes"]):
            reason = "reconciliation_required"
        elif state["control"].get("mode") != "parallel_test" and any(scene["status"] in {"claimed", "generating"} for scene in state["scenes"]):
            reason = "another_batch_is_active"
        elif not min(limits["remaining_total"], limits["remaining_today"], limits["remaining_run"]):
            reason = "generation_limit_reached"
        eligible = [scene["id"] for scene in pending if scene["id"] in allowed]
        if state["control"].get("mode") == "parallel_test":
            assigned = {a["scene_id"] for a in self.assignments(state["parallel_batch"])}
            eligible = [s["id"] for s in pending if self.parallel_ready(state, s) and s["id"] not in assigned]
        if reason is None and not eligible:
            reason = "no_pending_scene_in_allowlist"
        capacity = min(count, limits["remaining_total"], limits["remaining_today"], limits["remaining_run"])
        return {"eligible": eligible[:capacity] if reason is None else [], "blocked_reason": reason,
                "next_outside_allowlist": next((scene["id"] for scene in pending if scene["id"] not in allowed), None),
                "limits": limits}

    def status(self, count=1):
        with self.transaction() as state:
            counts = {status: sum(scene["status"] == status for scene in state["scenes"]) for status in sorted(STATES)}
            return {"repository": state["repository"], "enabled": state["control"]["enabled"],
                    "counts": counts, "parallel_batch": state.get("parallel_batch"), **self.next_jobs(state, count)}

    def claim(self, run_id, kind, count):
        require(kind in KINDS and 0 < count, "Invalid execution kind or batch size")
        require(re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_.-]{0,100}", run_id or ""), "Use a stable, short run ID")
        with self.transaction(write=True) as state:
            require(state["control"].get("mode") != "parallel_test", "Use assign-workers and claim-worker in parallel mode")
            require(not any(run["id"] == run_id for run in state["runs"]), "Run ID already exists; resume its records")
            jobs = self.next_jobs(state, count)
            require(bool(jobs["eligible"]), jobs["blocked_reason"] or "No eligible scenes")
            for sid in jobs["eligible"]:
                self.reference_cap(self.scene(state, sid))
            now = self.now()
            state["runs"].append({"id": run_id, "kind": kind, "started_at": now, "generation_calls": 0,
                                  "scene_ids": jobs["eligible"], "usage": {"status": "unavailable", "value": None}})
            for scene_id in jobs["eligible"]:
                scene = self.scene(state, scene_id)
                scene["status"] = "claimed"
                scene["claim"] = {"run_id": run_id, "claimed_at": now}
            return {"run_id": run_id, "claimed": jobs["eligible"],
                    "next_action": "Commit and publish this claim before begin. No image call is authorized yet."}

    def begin(self, run_id, scene_id, prompt_file, capability_file=None):
        with self.transaction(write=True) as state:
            scene = self.scene(state, scene_id)
            require(scene["status"] == "claimed" and scene["claim"]["run_id"] == run_id,
                    "Scene is not an unstarted claim owned by this run")
            require(state["control"]["enabled"] and scene_id in state["control"]["allowed_scene_ids"], "Production is not enabled for this scene")
            self.parallel_owner(state, run_id, scene)
            blocked_states = {"needs_reconciliation"} if state["control"].get("mode") == "parallel_test" else {"generating", "needs_reconciliation"}
            require(not any(item["status"] in blocked_states for item in state["scenes"]),
                    "Resolve the existing in-flight/ambiguous generation before beginning another")
            limits = self.limits(state, run_id)
            require(min(limits["remaining_total"], limits["remaining_today"], limits["remaining_run"]) > 0,
                    "Generation-call budget exhausted")
            prompt = fingerprint(self.root, prompt_file, "production")
            extension = state.get("parallel_batch", {}).get("text_continuation")
            if state["control"].get("mode") == "parallel_test":
                is_pilot = "text_only_pilot" in state["parallel_batch"]
                correction = state["parallel_batch"].get("correction")
                is_correction = correction and run_id == correction["new_run_id"]
                required_prompt = text_paths(scene, bool(extension))[1] if is_pilot else scene["prompt_path"]
                if is_correction:
                    required_prompt = CORRECTION_PROMPT
                require(prompt["path"] == required_prompt, "Use the exact assigned prompt")
                self.worker_preflight(state, scene, capability_file)
            else:
                self.reference_cap(scene)
            pilot = state.get("parallel_batch", {}).get("text_only_pilot")
            inputs = [fingerprint(self.root, text_paths(scene, bool(extension))[0] if pilot else scene["brief_path"])]
            if not pilot:
                inputs += [fingerprint(self.root, path, "assets") for path in scene["reference_paths"]]
            published = self.publication_checker(self.root, state["repository"])
            attempt = {"id": uuid.uuid4().hex, "run_id": run_id, "status": "reserved", "reserved_at": self.now(),
                       "tool": "image_gen", "prompt": prompt, "inputs": inputs,
                       "control_snapshot": {"repository": state["repository"], "mode": state["control"].get("mode")},
                       "claim_publication_commit": published, "usage": {"status": "unavailable", "value": None}}
            if pilot:
                attempt.update(request_mode="new_text_only_v1", editorial_review=(extension or pilot)["reviews"][scene_id])
            if pilot and is_correction:
                attempt.update(editorial_review=CORRECTION_REVIEW, inputs=[correction["inputs"][0], correction["inputs"][2]])
            scene["attempts"].append(attempt)
            scene["status"] = "generating"
            self.run(state, run_id)["generation_calls"] += 1
            return {"scene_id": scene_id, "attempt_id": attempt["id"], "budget_reserved": True,
                    "next_action": "Commit and publish the attempt, then authorize. Do not call the image tool before authorize succeeds."}

    def authorize(self, run_id, scene_id, capability_file=None):
        with self.transaction(write=True) as state:
            scene = self.scene(state, scene_id)
            require(scene["status"] == "generating" and scene["claim"]["run_id"] == run_id,
                    "No reserved generation owned by this run")
            require(state["control"]["enabled"] and scene_id in state["control"]["allowed_scene_ids"], "Production was paused")
            self.parallel_owner(state, run_id, scene)
            if state["control"].get("mode") == "parallel_test":
                require(not any(s["status"] == "needs_reconciliation" for s in state["scenes"]), "Reconciliation required")
                self.worker_preflight(state, scene, capability_file)
            else:
                self.reference_cap(scene)
            attempt = scene["attempts"][-1]
            require(attempt["status"] == "reserved" and not attempt.get("dispatch_id"),
                    "Attempt was already dispatched; reconcile its outcome and never authorize it again")
            control = state["control"]
            require(attempt.get("control_snapshot") == {"repository": state["repository"], "mode": control.get("mode")},
                    "Repository or production mode changed after reservation")
            limits = self.limits(state, run_id)
            now = self.now()
            zone = ZoneInfo(control["daily_timezone"])
            crosses_day = parse_time(attempt["reserved_at"]).astimezone(zone).date() != parse_time(now).astimezone(zone).date()
            require(limits["reserved_calls_total"] <= control["max_generation_calls_total"]
                    and limits["reserved_calls_run"] <= control["max_generation_calls_per_run"]
                    and limits["reserved_calls_today"] + int(crosses_day) <= control["max_generation_calls_per_day"],
                    "Generation limits were tightened or the dispatch day is full; do not generate")
            for item in [attempt["prompt"], *attempt["inputs"]]:
                require(fingerprint(self.root, item["path"]) == item, "Generation inputs changed after reservation")
            published = self.publication_checker(self.root, state["repository"])
            attempt.update({"status": "dispatched", "authorized_at": now, "dispatch_id": uuid.uuid4().hex,
                            "reservation_publication_commit": published})
            return {"dispatch_recorded": True, "generation_authorized": False, "scene_id": scene_id,
                    "attempt_id": attempt["id"], "dispatch_id": attempt["dispatch_id"], "run_id": run_id,
                    "reservation_publication_commit": published, "prompt": attempt["prompt"],
                    "instruction": "Commit and publish this one-time dispatch marker, then verify-publication. Only this uninterrupted worker may make one native image call. If interrupted, reconcile; never dispatch again."}

    def publication(self):
        with self.transaction() as state:
            published = self.publication_checker(self.root, state["repository"])
            return {"publication_verified": True, "published_commit": published,
                    "instruction": "Read-only publication proof, not a new image-call authorization. A pre-existing dispatch after interruption remains reconciliation-only."}

    def record(self, run_id, scene_id, image, recovered_by=None):
        with self.transaction(write=True) as state:
            scene = self.scene(state, scene_id)
            allowed_states = {"generating", "needs_reconciliation"} if recovered_by else {"generating"}
            require(scene["status"] in allowed_states and scene.get("claim", {}).get("run_id") == run_id,
                    "No matching unsaved attempt; use explicit reconciliation for interrupted work")
            require(bool(scene["attempts"]) and len(scene["attempts"]) == len(scene["artifacts"]) + 1, "Attempt absent or an image is already recorded")
            attempt = scene["attempts"][-1]
            require(attempt["run_id"] == run_id and attempt["status"] in {"dispatched", "needs_reconciliation"}
                    and attempt.get("dispatch_id") and attempt.get("authorized_at"), "Attempt has no recorded dispatch awaiting an image")
            require(fingerprint(self.root, attempt["prompt"]["path"]) == attempt["prompt"], "Saved generation prompt changed")
            self.parallel_owner(state, run_id, scene)
            artifact = fingerprint(self.root, image, "assets/originals")
            if state["control"].get("mode") == "parallel_test":
                base = CORRECTION_ORIGINAL if len(scene["attempts"]) == 2 else f"assets/originals/{scene_id}"
                require(artifact["path"] in {base + ".png", base + ".jpg"},
                        "Original must use its canonical scene filename")
            for item in attempt["inputs"]:
                if item["path"].startswith("assets/"):
                    require(item["path"] != artifact["path"] and item["sha256"] != artifact["sha256"],
                            "A reference image cannot be recorded as a newly generated original")
            for other in state["scenes"]:
                for path in other["reference_paths"]:
                    reference = fingerprint(self.root, path, "assets")
                    require(reference["path"] != artifact["path"] and reference["sha256"] != artifact["sha256"],
                            "A reference image cannot be recorded as a newly generated original")
            for catalog_name, collection_key in (("artworks.json", "artworks"), ("recovered-candidates.json", "artifacts")):
                catalog_path = self.root / "catalog" / catalog_name
                if catalog_path.exists():
                    catalog = strict_json(catalog_path)
                    for existing in catalog.get(collection_key, []):
                        require(existing.get("path") != artifact["path"] and existing.get("sha256") != artifact["sha256"],
                                "A preserved catalog asset cannot be recorded as a newly generated original")
            for other in state["scenes"]:
                for existing in other["artifacts"]:
                    require(existing["path"] != artifact["path"] and existing["sha256"] != artifact["sha256"],
                            "Image path/bytes already assigned to a scene")
            artifact.update(image_info(self.root / artifact["path"]))
            if state["control"].get("mode") == "parallel_test":
                require(artifact["path"].endswith(".png") == (artifact["mime_type"] == "image/png"), "Original extension/type mismatch")
            artifact.update({"role": "generated_original", "attempt_id": attempt["id"], "saved_at": self.now()})
            if recovered_by:
                artifact["recovered_by"] = recovered_by
            scene["artifacts"].append(artifact)
            scene["status"] = "generated"
            attempt["status"] = "saved"
            attempt["saved_at"] = artifact["saved_at"]
            return {"scene_id": scene_id, "artifact": artifact, "next_action": "Publish the saved original and queue, then obtain an actual visual review."}

    def review(self, scene_id, reviewer, decision, notes_file, inspected):
        require(inspected is True, "A reviewer must inspect actual image pixels before recording acceptance")
        require(decision in {"accept", "needs_revision"} and bool(reviewer.strip()), "Invalid review decision or identity")
        with self.transaction(write=True) as state:
            scene = self.scene(state, scene_id)
            require(scene["status"] == "generated", "Only an unreviewed, saved image may be reviewed")
            require(reviewer != scene["attempts"][-1]["run_id"], "Use an independent reviewer identity")
            if len(scene["artifacts"]) == 2 and scene_id == CORRECTION_SCENE:
                require(not git(self.root, "ls-tree", "HEAD", "--", CORRECTION_NOTES),
                        "Correction review notes already published; preserve existing evidence")
            artifact = scene["artifacts"][-1]
            actual = fingerprint(self.root, artifact["path"], "assets")
            require(all(actual[key] == artifact[key] for key in ("path", "sha256", "bytes")), "Image changed after recording")
            image_info(self.root / actual["path"])
            notes = fingerprint(self.root, notes_file, "production")
            text = (self.root / notes["path"]).read_text(encoding="utf-8").strip()
            require(len(text) >= 20, "Provide substantive notes from inspecting the actual image")
            scene["review"] = {"reviewer": reviewer, "decision": decision, "pixels_inspected": True,
                               "reviewed_at": self.now(), "image_sha256": artifact["sha256"], "notes": notes}
            scene["status"] = "accepted" if decision == "accept" else "needs_revision"
            allowed = state["control"]["allowed_scene_ids"]
            if state["control"].get("stop_after_pilot") and allowed and all(self.scene(state, item)["status"] == "accepted" for item in allowed):
                state["control"].update({"enabled": False, "stop_reason": "pilot_complete", "paused_at": self.now()})
            correction = state.get("parallel_batch", {}).get("correction")
            correction_pending = correction and len(self.scene(state, CORRECTION_SCENE)["artifacts"]) < 2
            if state["control"].get("mode") == "parallel_test" and not correction_pending and allowed and all(self.scene(state, item)["status"] in {"accepted", "needs_revision"} for item in allowed):
                state["control"].update({"enabled": False, "stop_reason": "parallel_test_complete" if all(self.scene(state, item)["status"] == "accepted" for item in allowed) else "parallel_test_needs_revision", "paused_at": self.now()})
            if (state.get("parallel_batch", {}).get("retired_dispatch") and not correction_pending
                    and all(self.scene(state, sid)["status"] in {"accepted", "needs_revision", RETIRED} for sid in allowed)):
                state["control"].update(enabled=False, stop_reason=RECOVERY_PAUSE, paused_at=self.now())
            return {"scene_id": scene_id, "status": scene["status"], "review": scene["review"], "production_enabled": state["control"]["enabled"]}

    def block(self, run_id, scene_id, reason):
        require(len(reason.strip()) >= 10, "Record the concrete reconciliation reason")
        with self.transaction(write=True) as state:
            scene = self.scene(state, scene_id)
            require(scene["status"] in {"claimed", "generating"} and scene["claim"]["run_id"] == run_id,
                    "Only this run's unfinished work may be blocked")
            scene["status"] = "needs_reconciliation"
            scene["reconciliation"] = {"reason": reason, "recorded_at": self.now(), "run_id": run_id}
            if scene["attempts"] and scene["attempts"][-1]["run_id"] == run_id:
                scene["attempts"][-1]["status"] = "needs_reconciliation"
            if state["control"].get("mode") == "parallel_test":
                state["control"].update({"enabled": False, "stop_reason": "reconciliation_required", "paused_at": self.now()})
            return {"scene_id": scene_id, "status": scene["status"], "generation_budget_refunded": False}

    def validate(self):
        with self.transaction() as state:
            archives = state.get("archived_batches", [])
            if archives:
                source = archives[-1]["source_commit"]
                paths = git(self.root, "ls-tree", "-r", source, "--", "production/runs")
                for entry in paths.splitlines():
                    metadata, path = entry.split("\t", 1)
                    _, kind, expected = metadata.split()
                    actual, _ = within(self.root, path, "production/runs")
                    require(kind == "blob" and git(self.root, "hash-object", "--no-filters", str(actual)) == expected,
                            f"Archived run receipt changed: {path}")
            for scene in state["scenes"]:
                fingerprint(self.root, scene["brief_path"])
                if state["control"].get("mode") == "parallel_test":
                    fingerprint(self.root, scene["prompt_path"])
                for path in scene["reference_paths"]:
                    fingerprint(self.root, path, "assets")
                for attempt in scene["attempts"]:
                    for item in [attempt["prompt"], *attempt["inputs"]]:
                        require(fingerprint(self.root, item["path"]) == item, "Recorded generation input has changed")
                for artifact in scene["artifacts"]:
                    actual = fingerprint(self.root, artifact["path"], "assets")
                    require(all(actual[key] == artifact[key] for key in ("path", "sha256", "bytes")), "Recorded image has changed")
                    info = image_info(self.root / actual["path"])
                    require(all(info[key] == artifact[key] for key in info), "Recorded image dimensions/type differ")
                if scene.get("review"):
                    review = scene["review"]
                    require(fingerprint(self.root, review["notes"]["path"]) == review["notes"], "Review notes changed")
                    require(review["image_sha256"] == scene["artifacts"][-1]["sha256"], "Review refers to different image bytes")
            return {"valid": True, "scene_count": len(state["scenes"]), "run_count": len(state["runs"]), "limits": self.limits(state)}

    def receipt(self, run_id):
        with self.transaction() as state:
            run = self.run(state, run_id)
            scenes = [self.scene(state, item) for item in run["scene_ids"]]
            if run.get("batch_id") == TEST_03:
                batch = state["parallel_batch"]
                limits = self.limits(state, run_id)
                accounting = {"run_reserved": run["generation_calls"],
                              "batch_reserved": limits["reserved_calls_total"] - batch["baseline_calls"],
                              "batch_max_new_calls": batch["max_new_calls"], "limits": limits}
            else:
                accounting = None
            return {"repository": state["repository"], "run": run,
                    **({"accounting": accounting} if accounting else {}),
                    "scenes": [{key: scene.get(key) for key in ("id", "status", "attempts", "artifacts", "review", "reconciliation")} for scene in scenes],
                    "continuation": self.next_jobs(state), "reported_at": self.now()}


def parser():
    result = argparse.ArgumentParser(description=__doc__)
    result.add_argument("--root", type=Path, default=Path(__file__).resolve().parents[1])
    commands = result.add_subparsers(dest="command", required=True)
    for name in ("status", "next"):
        commands.add_parser(name).add_argument("--count", type=int, default=1)
    commands.add_parser("validate")
    commands.add_parser("verify-publication")
    commands.add_parser("assign-workers")
    for name in ("rollover", "arm-batch", "close-batch"):
        command = commands.add_parser(name)
        command.add_argument("--batch-id", required=True)
        command.add_argument("--expected-head", required=True)
        if name == "rollover":
            command.add_argument("--prior-batch", required=True)
            command.add_argument("--plan-file", required=True)
    command = commands.add_parser("check-plan")
    command.add_argument("--batch-id", required=True)
    command.add_argument("--plan-file", required=True)
    commands.add_parser("activate-text-continuation").add_argument("--expected-head", required=True)
    commands.add_parser("activate-text-pilot").add_argument("--expected-head", required=True)
    commands.add_parser("resolve-test02").add_argument("--expected-head", required=True)
    commands.add_parser("release-test03-claim").add_argument("--expected-head", required=True)
    commands.add_parser("retire-000012-dispatch").add_argument("--expected-head", required=True)
    command = commands.add_parser("arm-000010-correction")
    command.add_argument("--run-id", required=True)
    command.add_argument("--expected-head", required=True)
    command = commands.add_parser("resume-worker")
    command.add_argument("--worker", choices=WORKERS, required=True)
    command.add_argument("--run-id", required=True)
    command.add_argument("--expected-head", required=True)
    command.add_argument("--reason", required=True)
    command = commands.add_parser("finish-partial")
    command.add_argument("--batch-id", required=True)
    command.add_argument("--expected-head", required=True)
    command.add_argument("--reason", required=True)
    command = commands.add_parser("claim-worker")
    command.add_argument("--worker", required=True, choices=["000004", "000005"])
    command.add_argument("--assignment-id", required=True)
    command.add_argument("--run-id", required=True)
    command.add_argument("--kind", required=True, choices=sorted(KINDS))
    command.add_argument("--capability-file")
    command = commands.add_parser("verify-dispatch")
    command.add_argument("--capability-file")
    command.add_argument("--run-id", required=True)
    command.add_argument("--scene", required=True)
    command.add_argument("--dispatch-id", required=True)
    command = commands.add_parser("claim")
    command.add_argument("--run-id", required=True)
    command.add_argument("--kind", choices=sorted(KINDS), required=True)
    command.add_argument("--count", type=int, default=1)
    for name in ("begin", "authorize", "record", "reconcile", "block"):
        command = commands.add_parser(name)
        command.add_argument("--run-id", required=True)
        command.add_argument("--scene", required=True)
        if name in {"begin", "authorize"}:
            command.add_argument("--capability-file")
        if name == "begin":
            command.add_argument("--prompt-file", required=True)
        if name in {"record", "reconcile"}:
            command.add_argument("--image", required=True)
        if name == "reconcile":
            command.add_argument("--recovered-by", required=True)
        if name == "block":
            command.add_argument("--reason", required=True)
    command = commands.add_parser("review")
    command.add_argument("--scene", required=True)
    command.add_argument("--reviewer", required=True)
    command.add_argument("--decision", choices=["accept", "needs_revision"], required=True)
    command.add_argument("--notes-file", required=True)
    command.add_argument("--inspected-image", action="store_true")
    commands.add_parser("receipt").add_argument("--run-id", required=True)
    return result


def main():
    arguments = parser().parse_args()
    queue = Queue(arguments.root)
    try:
        command = arguments.command
        if command in {"status", "next"}:
            require(arguments.count > 0, "Count must be positive")
            output = queue.status(arguments.count)
        elif command == "validate":
            output = queue.validate()
        elif command == "verify-publication":
            output = queue.publication()
        elif command == "assign-workers":
            output = queue.assign_workers()
        elif command == "rollover":
            output = queue.rollover(arguments.prior_batch, arguments.batch_id, arguments.expected_head, arguments.plan_file)
        elif command == "arm-batch":
            output = queue.arm_batch(arguments.batch_id, arguments.expected_head)
        elif command == "close-batch":
            output = queue.close_batch(arguments.batch_id, arguments.expected_head)
        elif command == "check-plan":
            output = queue.check_plan(arguments.batch_id, arguments.plan_file)
        elif command == "activate-text-continuation":
            output = queue.activate_text_continuation(arguments.expected_head)
        elif command == "activate-text-pilot":
            output = queue.activate_text_pilot(arguments.expected_head)
        elif command == "resolve-test02":
            output = queue.resolve_test02(arguments.expected_head)
        elif command == "release-test03-claim":
            output = queue.release_test03_claim(arguments.expected_head)
        elif command == "retire-000012-dispatch":
            output = queue.retire_000012(arguments.expected_head)
        elif command == "arm-000010-correction":
            output = queue.arm_correction(arguments.run_id, arguments.expected_head)
        elif command == "resume-worker":
            output = queue.resume_worker(arguments.worker, arguments.run_id, arguments.expected_head, arguments.reason)
        elif command == "finish-partial":
            output = queue.finish_partial(arguments.batch_id, arguments.expected_head, arguments.reason)
        elif command == "claim-worker":
            output = queue.claim_worker(arguments.worker, arguments.assignment_id, arguments.run_id, arguments.kind, arguments.capability_file)
        elif command == "verify-dispatch":
            output = queue.verify_dispatch(arguments.run_id, arguments.scene, arguments.dispatch_id, arguments.capability_file)
        elif command == "claim":
            output = queue.claim(arguments.run_id, arguments.kind, arguments.count)
        elif command == "begin":
            output = queue.begin(arguments.run_id, arguments.scene, arguments.prompt_file, arguments.capability_file)
        elif command == "authorize":
            output = queue.authorize(arguments.run_id, arguments.scene, arguments.capability_file)
        elif command in {"record", "reconcile"}:
            output = queue.record(arguments.run_id, arguments.scene, arguments.image, getattr(arguments, "recovered_by", None))
        elif command == "review":
            output = queue.review(arguments.scene, arguments.reviewer, arguments.decision, arguments.notes_file, arguments.inspected_image)
        elif command == "block":
            output = queue.block(arguments.run_id, arguments.scene, arguments.reason)
        else:
            output = queue.receipt(arguments.run_id)
        print(json.dumps(output, indent=2, ensure_ascii=False, allow_nan=False))
        return 0
    except (QueueError, OSError, KeyError, TypeError, ValueError) as exc:
        print(json.dumps({"error": str(exc), "generation_authorized": False}, ensure_ascii=False), file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
