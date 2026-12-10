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
TERMINAL_PAUSES = {"parallel_test_complete", "parallel_test_needs_revision"}
WORKERS = ["000004", "000005"]
TEST_02_SCENES = ["genesis-006-v013-v017", "genesis-006-v018-v022"]
KINDS = {"foreground", "scheduled", "background_automation", "inline_automation", "subagent"}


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
        attempts = set()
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
                require(attempt.get("status") in {"reserved", "dispatched", "saved", "needs_reconciliation"}, "Invalid attempt state")
                parse_time(attempt.get("reserved_at"))
                if attempt.get("status") in {"dispatched", "saved"}:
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
        for run in runs:
            require(type(run.get("generation_calls")) is int and run["generation_calls"] == counts[run["id"]],
                    "Run count differs from the immutable attempt ledger")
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


    def validate_parallel(self, state, attempt_count):
        """Additive schema-1 extension. Pilot history remains immutable."""
        control = state["control"]
        batch = state.get("parallel_batch")
        require(isinstance(batch, dict), "Parallel batch missing")
        require(re.fullmatch(r"[a-z0-9-]+", batch.get("id", "")), "Invalid batch identity")
        workers = batch.get("workers")
        require(workers == WORKERS, "Unknown worker pool")
        baseline, budget = batch.get("baseline_calls"), batch.get("max_new_calls")
        require(type(baseline) is int and type(budget) is int and baseline >= 0 and 0 <= budget <= 2,
                "Invalid bounded test budget")
        require(baseline <= attempt_count <= baseline + budget, "Parallel test attempt ledger exceeds its budget")
        require(control["max_generation_calls_total"] <= baseline + budget
                and control["max_generation_calls_per_run"] <= 1, "Parallel limits exceed the authorized test")
        allowed = set(control["allowed_scene_ids"])
        if batch["id"] == "parallel-test-02":
            require(baseline == 5 and control["allowed_scene_ids"] == TEST_02_SCENES
                    and batch.get("rollover_source"), "Test 02 must preserve five calls and use the two approved scenes")
        if batch.get("rollover_source"):
            require(budget == 2 and len(allowed) == 2
                    and control["max_generation_calls_total"] == baseline + budget
                    and control["max_generation_calls_per_day"] == baseline + budget
                    and control["max_generation_calls_per_run"] == 1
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
        require(all(len(s["attempts"]) <= 1 for s in state["scenes"] if s["id"] in allowed),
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
        assignments = batch.get("assignments")
        require(isinstance(assignments, dict) and set(assignments) <= set(workers), "Invalid assignments")
        seen_scenes, seen_ids, seen_runs = set(), set(), set()
        if batch.get("rollover_source"):
            require(not assignments or set(assignments) == set(workers), "Partial worker assignments")
        for worker, assignment in assignments.items():
            parse_time(assignment.get("assigned_at"))
            require(re.fullmatch(r"[a-f0-9]{40}", assignment.get("source_commit", "")), "Invalid assignment checkpoint")
            sid = assignment.get("scene_id")
            aid = assignment.get("id", "")
            require(sid in allowed and sid not in seen_scenes, "Duplicate or unapproved assignment")
            require(re.fullmatch(r"[a-f0-9]{32}", aid) and aid not in seen_ids, "Invalid or duplicate assignment ID")
            require(assignment.get("batch_id") == batch["id"], "Assignment belongs to a different batch")
            if batch["id"] == "parallel-test-02":
                require(sid == TEST_02_SCENES[workers.index(worker)], "Unexpected Test 02 worker scene")
            seen_scenes.add(sid)
            seen_ids.add(aid)
            scene = self.scene(state, sid)
            run_id = assignment.get("run_id")
            if run_id is None:
                require(scene["status"] == "pending" and not scene.get("claim"), "Unclaimed assignment is not pending")
            else:
                require(run_id not in seen_runs, "Duplicate worker run")
                seen_runs.add(run_id)
                run = self.run(state, run_id)
                claim = scene.get("claim", {})
                require(claim.get("run_id") == run_id and claim.get("worker") == worker
                        and claim.get("assignment_id") == aid and run.get("worker") == worker
                        and run.get("assignment_id") == aid and run.get("batch_id") == batch["id"]
                        and run["scene_ids"] == [sid] and scene["status"] != "pending",
                        "Worker ownership does not match its durable assignment")
                require(all(attempt["run_id"] == run_id for attempt in scene["attempts"]),
                        "Attempt does not belong to the assigned worker")
        for scene in state["scenes"]:
            if scene["id"] in allowed and scene["status"] != "pending":
                require(scene["id"] in seen_scenes and scene.get("claim", {}).get("run_id") in seen_runs,
                        "Test scene has no assigned owner")

    def terminal_batch(self, state):
        control = state["control"]
        batch = state["parallel_batch"]
        require(not control["enabled"] and control.get("stop_reason") in TERMINAL_PAUSES,
                "Batch must be terminal and paused after review")
        parse_time(control.get("paused_at"))
        require(set(batch["assignments"]) == set(batch["workers"]), "Terminal batch lacks both assignments")
        allowed = control["allowed_scene_ids"]
        require(len(allowed) == batch["max_new_calls"] == 2, "Terminal batch lacks the two allowed scenes")
        require(not any(s["status"] in {"claimed", "generating", "generated", "needs_reconciliation"}
                        for s in state["scenes"]), "Batch has unfinished scenes")
        require(all(a["status"] == "saved" for s in state["scenes"] for a in s["attempts"]),
                "Batch has unresolved attempts")
        for sid in allowed:
            scene = self.scene(state, sid)
            review = scene.get("review") or {}
            decision = {"accepted": "accept", "needs_revision": "needs_revision"}.get(scene["status"])
            require(decision and len(scene["attempts"]) == len(scene["artifacts"]) == 1
                    and review.get("decision") == decision and review.get("pixels_inspected") is True
                    and review.get("reviewer") and review["reviewer"] != scene["attempts"][0]["run_id"]
                    and scene["artifacts"][0].get("attempt_id") == scene["attempts"][0]["id"],
                    "Terminal scene lacks its saved attempt and independent review")
        all_accepted = all(self.scene(state, sid)["status"] == "accepted" for sid in allowed)
        expected_reason = "parallel_test_complete" if all_accepted else "parallel_test_needs_revision"
        require(control["stop_reason"] == expected_reason, "Terminal outcomes do not match the pause reason")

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
            mutable = {"status", "claim", "attempts", "artifacts", "review", "reconciliation"}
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
            assigned = {a["id"] for a in entry["batch"]["assignments"].values()}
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
                    and not seen_assignments.intersection(a["id"] for a in active["assignments"].values()),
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

    def rollover(self, prior_batch, batch_id, expected_head, plan_file):
        with self.transaction(write=True) as state:
            head = self.require_checkpoint(state, expected_head)
            require(state["parallel_batch"]["id"] == prior_batch, "Current batch identity differs")
            self.terminal_batch(state)
            archives = state.get("archived_batches", [])
            require(re.fullmatch(r"parallel-test-\d{2,}", batch_id)
                    and batch_id != prior_batch and not any(e["batch"]["id"] == batch_id for e in archives), "Invalid or reused new batch ID")
            plan_path, _ = within(self.root, plan_file, "production/editorial")
            plan = strict_json(plan_path)
            require(plan["batch_id"] == batch_id and len(plan["scenes"]) == 2, "Plan must specify two scenes for the requested batch")
            prior_ids = {s["id"] for s in state["scenes"]}
            catalog = strict_json(self.root / "catalog/genesis-scene-plan.json")
            catalog_by_id = {entry["id"]: entry for entry in catalog["scenes"]}
            prepared = []
            for item in plan["scenes"]:
                sid = item["id"]
                require(sid not in prior_ids, "Cannot reuse a previous scene")
                prior_ids.add(sid)
                planned = catalog_by_id[sid]
                for name in ("chapter", "verse_start", "verse_end", "production_sequence", "title"):
                    require(item[name] == planned[name], "Prepared scene differs from catalog")
                scene = {**item, "status": "pending", "ready_for_generation": True, "attempts": [],
                         "artifacts": [], "review": None}
                require(not any(key in item for key in ("claim", "attempts", "artifacts", "review", "reconciliation",
                                                        "status", "ready_for_generation", "blocked_reason")),
                        "Editorial plan contains worker state")
                self.check_editorial(scene)
                prepared.append(scene)
            if not archives or archives[-1]["batch"]["id"] != prior_batch:
                checkpoint = self.archive_batch(state, prior_batch, head)["source_commit"]
            else:
                checkpoint = archives[-1]["source_commit"]
            baseline = self.limits(state)["reserved_calls_total"]
            state["scenes"].extend(prepared)
            state["parallel_batch"] = {"id": batch_id, "rollover_source": checkpoint, "workers": WORKERS,
                                       "baseline_calls": baseline, "max_new_calls": 2, "assignments": {}}
            state["control"] = {"enabled": False, "mode": "parallel_test", "stop_reason": "awaiting_arm",
                                "allowed_scene_ids": [s["id"] for s in prepared],
                                "max_generation_calls_total": baseline + 2, "max_generation_calls_per_run": 1,
                                "max_generation_calls_per_day": baseline + 2, "daily_timezone": "America/Boise",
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
            require(all(s["status"] in {"pending", "accepted", "needs_revision"} for s in state["scenes"]),
                    "Unfinished work blocks arming")
            for sid in control["allowed_scene_ids"]:
                scene = self.scene(state, sid)
                require(self.parallel_ready(state, scene), "Scene is not ready")
                self.check_editorial(scene)
            limits = self.limits(state)
            require(min(limits["remaining_total"], limits["remaining_today"]) == 2, "Two calls must be available")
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
        assignment = state["parallel_batch"]["assignments"].get(worker, {})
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
            assigned_ids = {a["scene_id"] for a in assignments.values()}
            candidates = sorted((s for s in state["scenes"] if self.parallel_ready(state, s)
                                 and s["id"] not in assigned_ids),
                                key=lambda s: (s["production_sequence"], s["id"]))
            limits = self.limits(state)
            # Unspent assignments also occupy a slot; don't over-assign against remaining budget.
            held = sum(not self.scene(state, a["scene_id"])["attempts"] for a in assignments.values())
            available = max(0, min(limits["remaining_total"], limits["remaining_today"]) - held)
            if batch.get("rollover_source") and not assignments:
                require(len(candidates) == available == 2, "Both worker slots must be assignable together")
            created = {}
            for worker in batch["workers"]:
                if worker in assignments or not candidates or available <= 0:
                    continue
                scene = candidates.pop(0)
                a = {"id": uuid.uuid4().hex, "batch_id": batch["id"], "scene_id": scene["id"],
                     "run_id": None, "assigned_at": self.now(), "source_commit": published}
                assignments[worker] = a
                created[worker] = a
                available -= 1
            return {"created": created, "assignments": assignments, "source_commit": published,
                    "instruction": "Publish by expected-head update; no image call is authorized."}

    def claim_worker(self, worker, assignment_id, run_id, kind):
        require(kind in KINDS and re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_.-]{0,100}", run_id or ""),
                "Invalid run identity or kind")
        with self.transaction(write=True) as state:
            control = state["control"]
            require(control.get("mode") == "parallel_test" and control["enabled"],
                    "Parallel production is not enabled")
            require(not any(s["status"] == "needs_reconciliation" for s in state["scenes"]),
                    "Reconciliation required before claiming more work")
            require(not any(r["id"] == run_id for r in state["runs"]), "Run ID already exists")
            batch = state["parallel_batch"]
            a = batch["assignments"].get(worker, {})
            require(a.get("id") == assignment_id and a.get("run_id") is None,
                    "No matching unused assignment for this worker")
            scene = self.scene(state, a["scene_id"])
            require(self.parallel_ready(state, scene), "Assigned scene is no longer ready")
            limits = self.limits(state, run_id)
            require(min(limits["remaining_total"], limits["remaining_today"], limits["remaining_run"]) > 0,
                    "Generation-call budget exhausted")
            published = self.publication_checker(self.root, state["repository"])
            now = self.now()
            a["run_id"] = run_id
            scene["status"] = "claimed"
            scene["claim"] = {"run_id": run_id, "worker": worker, "assignment_id": assignment_id,
                              "claimed_at": now, "assignment_publication_commit": published}
            state["runs"].append({"id": run_id, "kind": kind, "started_at": now, "generation_calls": 0,
                                  "scene_ids": [scene["id"]], "worker": worker, "assignment_id": assignment_id,
                                  "batch_id": batch["id"], "usage": {"status": "unavailable", "value": None}})
            return {"run_id": run_id, "claimed": [scene["id"]], "assignment_id": assignment_id,
                    "instruction": "Publish the claim before beginning its one attempt."}

    def verify_dispatch(self, run_id, scene_id, dispatch_id):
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
            assigned = {a["scene_id"] for a in state["parallel_batch"]["assignments"].values()}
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
            now = self.now()
            state["runs"].append({"id": run_id, "kind": kind, "started_at": now, "generation_calls": 0,
                                  "scene_ids": jobs["eligible"], "usage": {"status": "unavailable", "value": None}})
            for scene_id in jobs["eligible"]:
                scene = self.scene(state, scene_id)
                scene["status"] = "claimed"
                scene["claim"] = {"run_id": run_id, "claimed_at": now}
            return {"run_id": run_id, "claimed": jobs["eligible"],
                    "next_action": "Commit and publish this claim before begin. No image call is authorized yet."}

    def begin(self, run_id, scene_id, prompt_file):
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
            if state["control"].get("mode") == "parallel_test":
                require(prompt["path"] == scene["prompt_path"], "Use the exact assigned prompt")
            inputs = [fingerprint(self.root, scene["brief_path"])]
            inputs += [fingerprint(self.root, path, "assets") for path in scene["reference_paths"]]
            published = self.publication_checker(self.root, state["repository"])
            attempt = {"id": uuid.uuid4().hex, "run_id": run_id, "status": "reserved", "reserved_at": self.now(),
                       "tool": "image_gen", "prompt": prompt, "inputs": inputs,
                       "control_snapshot": {"repository": state["repository"], "mode": state["control"].get("mode")},
                       "claim_publication_commit": published, "usage": {"status": "unavailable", "value": None}}
            scene["attempts"].append(attempt)
            scene["status"] = "generating"
            self.run(state, run_id)["generation_calls"] += 1
            return {"scene_id": scene_id, "attempt_id": attempt["id"], "budget_reserved": True,
                    "next_action": "Commit and publish the attempt, then authorize. Do not call the image tool before authorize succeeds."}

    def authorize(self, run_id, scene_id):
        with self.transaction(write=True) as state:
            scene = self.scene(state, scene_id)
            require(scene["status"] == "generating" and scene["claim"]["run_id"] == run_id,
                    "No reserved generation owned by this run")
            require(state["control"]["enabled"] and scene_id in state["control"]["allowed_scene_ids"], "Production was paused")
            self.parallel_owner(state, run_id, scene)
            if state["control"].get("mode") == "parallel_test":
                require(not any(s["status"] == "needs_reconciliation" for s in state["scenes"]), "Reconciliation required")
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
            require(bool(scene["attempts"]) and not scene["artifacts"], "Attempt absent or an image is already recorded")
            attempt = scene["attempts"][-1]
            require(attempt["run_id"] == run_id and attempt["status"] in {"dispatched", "needs_reconciliation"}
                    and attempt.get("dispatch_id") and attempt.get("authorized_at"), "Attempt has no recorded dispatch awaiting an image")
            require(fingerprint(self.root, attempt["prompt"]["path"]) == attempt["prompt"], "Saved generation prompt changed")
            self.parallel_owner(state, run_id, scene)
            artifact = fingerprint(self.root, image, "assets/originals")
            if state["control"].get("mode") == "parallel_test":
                require(artifact["path"] in {f"assets/originals/{scene_id}.png", f"assets/originals/{scene_id}.jpg"},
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
            if state["control"].get("mode") == "parallel_test" and allowed and all(self.scene(state, item)["status"] in {"accepted", "needs_revision"} for item in allowed):
                state["control"].update({"enabled": False, "stop_reason": "parallel_test_complete" if all(self.scene(state, item)["status"] == "accepted" for item in allowed) else "parallel_test_needs_revision", "paused_at": self.now()})
            return {"scene_id": scene_id, "status": scene["status"], "review": scene["review"], "production_enabled": state["control"]["enabled"]}

    def block(self, run_id, scene_id, reason):
        require(len(reason.strip()) >= 10, "Record the concrete reconciliation reason")
        with self.transaction(write=True) as state:
            scene = self.scene(state, scene_id)
            require(scene["status"] in {"claimed", "generating"} and scene["claim"]["run_id"] == run_id,
                    "Only this run's unfinished work may be blocked")
            scene["status"] = "needs_reconciliation"
            scene["reconciliation"] = {"reason": reason, "recorded_at": self.now(), "run_id": run_id}
            if scene["attempts"]:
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
            return {"repository": state["repository"], "run": run,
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
    command = commands.add_parser("claim-worker")
    command.add_argument("--worker", required=True, choices=["000004", "000005"])
    command.add_argument("--assignment-id", required=True)
    command.add_argument("--run-id", required=True)
    command.add_argument("--kind", required=True, choices=sorted(KINDS))
    command = commands.add_parser("verify-dispatch")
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
        elif command == "claim-worker":
            output = queue.claim_worker(arguments.worker, arguments.assignment_id, arguments.run_id, arguments.kind)
        elif command == "verify-dispatch":
            output = queue.verify_dispatch(arguments.run_id, arguments.scene, arguments.dispatch_id)
        elif command == "claim":
            output = queue.claim(arguments.run_id, arguments.kind, arguments.count)
        elif command == "begin":
            output = queue.begin(arguments.run_id, arguments.scene, arguments.prompt_file)
        elif command == "authorize":
            output = queue.authorize(arguments.run_id, arguments.scene)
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
