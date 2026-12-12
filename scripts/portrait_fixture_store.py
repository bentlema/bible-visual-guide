"""Draft-only v2 adapter for a local bare fixture repository. No native tool entry."""
import hashlib
import json
from datetime import datetime
from pathlib import Path
import subprocess
import tempfile
import time
import uuid
from zoneinfo import ZoneInfo

import portrait_fencing as fence
from portrait_key import verified_member
from portrait_queue import BASE, LEDGER, MANIFEST, REVIEW, UUID, PortraitQueue, q, verify_decodable_original

REF = "refs/heads/portrait-fixture"
ZONE = ZoneInfo("America/Boise")


def git(root, *args):
    return subprocess.check_output(["git", "-C", str(root), *map(str, args)], text=True).strip()


def reviewed(queue, state):
    people = queue.manifest()
    review = q.strict_json(queue.file(REVIEW))
    fence.require(state["manifest"] == review["manifest"] == queue.pin(MANIFEST)
                  and state["review"] == queue.pin(REVIEW)
                  and review["reviewer"] == "000006" and review["decision"] == "ready"
                  and UUID.fullmatch(review["scheduler_run"])
                  and review["adapter"] == queue.pin("scripts/portrait_queue.py")
                  and review["queue_helpers"] == queue.pin("scripts/queue.py"), "Reviewed inputs changed")
    return people


def day(epoch):
    return datetime.fromtimestamp(epoch, ZONE).date()


def check_capacity(state, now, limits, person=None):
    """Absolute caps, with independently supplied usage outside this ledger."""
    keys = ("total", "daily", "per_run", "outside_total", "outside_today", "remaining")
    fence.require(all(type(limits.get(k)) is int and limits[k] >= 0 for k in keys)
                  and limits.get("observed_at") == now and limits.get("available") is True
                  and limits["outside_today"] <= limits["outside_total"], "Missing fresh fixture capacity")
    total = daily = outstanding = 0
    for row in state["legacy"]["assignments"].values():
        stage = row["state"]
        if stage in {"assigned", "claimed", "reserved", "dispatched", "saved", "spent-no-original"}:
            total += 1
            pending = stage not in {"saved", "spent-no-original"}
            outstanding += pending
            dates = [q.parse_time(row[k]).astimezone(ZONE).date() for k in
                     ("reserved_at", "authorized_at", "saved_at") if k in row]
            daily += pending or not dates or day(now) in dates
    for identity, row in state["jobs"].items():
        if identity == person or row["state"] == "quarantined-claim":
            continue
        total += 1
        pending = row["state"] != "saved"
        outstanding += pending
        daily += pending or day(now) in {day(t) for t in row["charge_times"]}
    fence.require(total + limits["outside_total"] + 1 <= limits["total"]
                  and daily + limits["outside_today"] + 1 <= limits["daily"]
                  and limits["remaining"] > outstanding and limits["per_run"] >= 1,
                  "Insufficient capacity")


class FixtureStore:
    def __init__(self, bare, capacity, clock=time.time):
        self.bare = Path(bare).resolve(strict=True)
        fence.require(git(self.bare, "rev-parse", "--is-bare-repository") == "true", "Require local bare fixture")
        self.capacity = capacity
        self.clock = clock

    def head(self):
        return git(self.bare, "rev-parse", REF)

    def publish(self, expected, change):
        fence.require(self.head() == expected, "Stale fixture head")
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            git(root, "clone", "-q", "--no-local", "--branch", "portrait-fixture", str(self.bare), ".")
            fence.require(git(root, "rev-parse", "HEAD") == expected, "Stale checkout")
            queue = PortraitQueue(root)
            state = q.strict_json(queue.file(LEDGER))
            fence.require(q.strict_json(queue.file("production/queue.json"))["control"]["enabled"] is False,
                          "Narrative queue enabled")
            state, paths = change(queue, state)
            q.atomic_json(queue.file(LEDGER), state)
            git(root, "add", "--", LEDGER, *paths)
            git(root, "-c", "user.name=Fixture", "-c", "user.email=fixture@example.invalid",
                "commit", "-qm", "Fixture transition " + uuid.uuid4().hex)
            proposed = git(root, "rev-parse", "HEAD")
            # Each candidate has the exact expected parent and a unique commit.
            # Ambiguous acknowledgement never grants tool entry or triggers a replay.
            fence.require(git(root, "rev-parse", "HEAD^") == expected, "Unexpected proposal parent")
            git(root, "push", "-q", "--force-with-lease=" + REF + ":" + expected, "origin", "HEAD:" + REF)
            fence.require(self.head() == proposed, "Winning transition no longer current")
            return proposed

    def migrate(self, expected):
        def change(queue, legacy):
            reviewed(queue, legacy)
            state = fence.migrate(legacy, q.strict_json(queue.file(MANIFEST)))
            state["source"] = {"head": expected, "ledger": queue.pin(LEDGER)}
            return state, []
        return self.publish(expected, change)

    def consume_for_fixture(self, expected, worker, occurrence, token, person, dispatch, fake_call):
        """Only the caller that published consumption can cross this test seam."""
        winner = self.transition(expected, "consume", worker, occurrence, token, person=person, dispatch=dispatch)
        state = json.loads(git(self.bare, "show", winner + ":" + str(LEDGER)))
        row = state["jobs"][person]
        now = int(self.clock())
        fence.require(row["last_at"] <= now < row["expires"], "Lease expired before fixture entry")
        fence.require(day(row["last_at"]) == day(now), "Service day changed before fixture entry")
        check_capacity(state, now, self.capacity(), person)
        fence.require(self.head() == winner, "Stale consumption readback")
        return fake_call(row["parameters"])

    def transition(self, expected, action, worker, occurrence, token, *, person=None,
                   ttl=300, dispatch=None, original=None):
        def change(queue, state):
            people = reviewed(queue, state["legacy"])
            revision = state["revision"]
            now = int(self.clock())
            if action == "quarantine":
                return fence.quarantine(state, revision, person, now=now), []
            fence.require(UUID.fullmatch(occurrence), "Invalid occurrence")
            if action in {"claim", "reserve", "authorize", "consume"}:
                limits = self.capacity()
                check_capacity(state, now, limits, None if action == "claim" else person)
            if action == "claim":
                state, selected = fence.claim(state, revision, worker, occurrence, token,
                                             limit=limits["remaining"], now=now, ttl=ttl)
                entry = people[selected]
                row = state["jobs"][selected]
                row.update(run=occurrence, prompt=entry["prompt"], profile=entry["profile"], charge_times=[],
                           parameters={"prompt": queue.file(entry["prompt"]["path"]).read_bytes().decode("utf-8"),
                                       "transparent_background": False})
                return state, []
            row = state["jobs"][person]
            fence.require((row["worker"], row["run"]) == (worker, occurrence), "Delivery mismatch")
            if action == "record":
                return record(queue, state, people, person, token, dispatch, original, now)
            state = fence.advance(state, revision, person, token, action, now=now, dispatch=dispatch)
            state["jobs"][person]["charge_times"].append(now)
            return state, []
        return self.publish(expected, change)


def record(queue, state, people, person, token, dispatch, original, now):
    # All changes remain inside a disposable clone until strict verification succeeds.
    data = Path(original).read_bytes()
    info = q.image_info(Path(original))
    verify_decodable_original(data, info)
    blob = hashlib.sha1(f"blob {len(data)}\0".encode() + data).hexdigest()
    fence.require(blob not in git(queue.root, "ls-tree", "-r", "--format=%(objectname)", "HEAD").splitlines(),
                  "Previously published original")
    digest = hashlib.sha256(data).hexdigest()
    for rows in (state["legacy"]["assignments"], state["jobs"]):
        fence.require(all(row.get("original", {}).get("sha256") != digest for row in rows.values()),
                      "Duplicate recorded original")
    extension = ".png" if info["mime_type"] == "image/png" else ".jpg"
    output = BASE / "originals" / (person + extension)
    row = state["jobs"][person]
    receipt = BASE / "receipts" / (person + "-" + row["run"] + ".json")
    for path in (output, receipt):
        fence.require(not queue.file(path).exists(), "Artifact already exists")
        queue.file(path).parent.mkdir(parents=True, exist_ok=True)
    saved = fence.prepare_record(state, state["revision"], person, token, now=now, dispatch=dispatch)
    row = saved["jobs"][person]
    queue.file(output).write_bytes(data)
    row.update(state="saved", original=queue.pin(output), image=info,
               owner_review="pending", independent_review="pending")
    q.atomic_json(queue.file(receipt), {**row, "person_id": person})
    row["receipt"] = queue.pin(receipt)
    verified_member(queue, person, people, saved["jobs"])
    return saved, [output, receipt]
