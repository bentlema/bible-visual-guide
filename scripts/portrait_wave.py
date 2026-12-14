"""Bounded foreground workers with one main publisher and one charge per identity.

The coordinator owns publication and authenticates GitHub checks and direct worker
messages. This module cannot generate an image or activate a scheduler task.
"""
import hashlib
import os
from pathlib import Path
import re
import secrets

from bilhah_foreground import check_capacity
from jacob_trial import (BATCH_DEPENDENCIES, BATCH_SCOPE, FirstPortraitBatch, admission_records,
                         assigned_identities, existing_original_ids, fresh, preserve, review_scope)
from portrait_queue import BASE, LEDGER, MANIFEST, SLUG, q

CHARGE = "Charge portrait wave "
SAVE = "Save portrait wave "
FILES = (*BATCH_DEPENDENCIES, "scripts/portrait_wave.py", "scripts/portrait_sibling_guard.py",
         "scripts/validate_portrait_push.py")
HOLDS = {"A": "held", "B": "held", "C": "paused", "watchdog": "paused"}


def validate_roster(roster):
    width = len(roster)
    q.require(width in (2, 3), "Only two or three foreground workers")
    seen = set()
    for key in ("execution", "session", "batch_id", "claimant_sha256"):
        values = {s[key] for s in roster}
        q.require(len(values) == width and all(isinstance(v, str) and v.strip() for v in values),
                  "Worker identity, session, batch or claimant reused")
    for slot in roster:
        q.require(re.fullmatch("[0-9a-f]{64}", slot["claimant_sha256"])
                  and SLUG.fullmatch(slot["batch_id"]), "Invalid claimant or batch")
        names = slot["people"]
        q.require(type(names) is list and len(names) == len(roster[0]["people"])
                  and 1 <= len(names) <= 10 // width and all(SLUG.fullmatch(n) for n in names)
                  and len(set(names)) == len(names) and not seen.intersection(names), "Invalid worker split")
        seen.update(names)


def load_slot(queue, path):
    FirstPortraitBatch(path, ("check",))
    source, review, pin = admission_records(queue, path)
    review_scope(source, review, pin, BATCH_SCOPE, source["session"])
    roster = source["parallel"]
    validate_roster(roster)
    slot = next(s for s in roster if s["batch_id"] == path.parent.name)
    q.require(all(slot[k] == source[k] for k in slot) and source["max_calls"] == len(slot["people"])
              and source["manifest"] == queue.pin(MANIFEST)
              and source["implementation"] == [queue.pin(f) for f in BATCH_DEPENDENCIES]
              and source["parallel_implementation"] == [queue.pin(f) for f in FILES]
              and source["holds"] == HOLDS and source["service_limit_reached"] is False
              and review["reviewer"] not in [s["execution"] for s in roster], "Unreviewed worker or inputs")
    return source


def plan(queue, roster, rows):
    """Take the same index from each worker only after the previous wave settled."""
    validate_roster(roster)
    done = []
    for slot in roster:
        path = BASE / "incidents/batches" / slot["batch_id"] / "admission.json"
        source = load_slot(queue, path)
        q.require(source["parallel"] == roster, "Different admitted roster")
        previous = {p for p, r in rows.items() if r.get("admission", {}).get("path") == str(path)}
        q.require(previous == set(slot["people"][:len(previous)])
                  and all(rows[p]["state"] == "saved" and rows[p]["session"] == slot["session"]
                          and rows[p]["admission"] == queue.pin(path) for p in previous),
                  "Previous wave is incomplete")
        done.append(len(previous))
    q.require(len(set(done)) == 1 and done[0] < len(roster[0]["people"]), "Uneven or completed batch")
    return [s["people"][done[0]] for s in roster]


def charge(queue, expected, roster, controls, capabilities):
    """Prepare a single atomic charge commit. No live work until verified push CI."""
    with queue.transition() as (ledger, people, head):
        rows = ledger["assignments"]
        targets = plan(queue, roster, rows)
        q.require(head == expected and controls == HOLDS, "Head or worker status changed")
        q.require(set(targets).isdisjoint(assigned_identities(rows) | existing_original_ids(queue)),
                  "Portrait already attempted")
        for slot, name in zip(roster, targets):
            path = BASE / "incidents/batches" / slot["batch_id"] / "admission.json"
            source = load_slot(queue, path)
            fresh(queue, source)
            if name == slot["people"][0]:
                q.require(source["ledger"] == queue.pin(LEDGER), "Admission ledger changed")
            entry = people[name]
            q.require(entry["reason"] == "missing-first-candidate", "First candidates only")
            q.text_only_preflight(queue.root, entry["prompt"]["path"], capabilities[name])
            cap = q.strict_json(capabilities[name])
            check_capacity(queue, source, cap, rows)
            rows[name] = dict(id=secrets.token_hex(16), attempt=secrets.token_hex(16), dispatch=secrets.token_hex(16),
                              worker="foreground", session=slot["session"], state="dispatched", authorized_at=queue.now(),
                              assigned_from=head, execution_kind="independent-portrait-batch", admission=queue.pin(path),
                              prompt=entry["prompt"], profile=entry["profile"],
                              profile_record_sha256=entry["profile_record_sha256"])
        queue.save(ledger)
        return targets


def release(queue, head, person, execution, dispatch, claimant, capability, controls, root):
    """Consume once in the addressed worker after confirming exact successful push CI."""
    root = Path(root).resolve(strict=True)
    q.require(not root.is_relative_to(queue.root) and not (root / "halted").exists(), "No active staging area")
    with queue.transition() as (ledger, people, live):
        row = ledger["assignments"][person]
        path = Path(row["admission"]["path"])
        source = load_slot(queue, path)
        q.require(capability.resolve().is_relative_to(root)
                  and hashlib.sha256(str(root).encode()).hexdigest() == source["staging_sha256"],
                  "Wrong release directory")
        q.require(live == head and row["state"] == "dispatched" and row["dispatch"] == dispatch
                  and row["session"] == source["session"] and row["admission"] == queue.pin(path)
                  and person in source["people"] and execution == source["execution"]
                  and hashlib.sha256(claimant).hexdigest() == source["claimant_sha256"]
                  and controls == HOLDS and row["assigned_from"] == q.git(queue.root, "rev-parse", head + "^"),
                  "Charge, worker, claimant or controls differ")
        q.text_only_preflight(queue.root, people[person]["prompt"]["path"], capability)
        cap = q.strict_json(capability)
        check_capacity(queue, source, cap, {k:v for k,v in ledger["assignments"].items() if k != person})
        fresh(queue, source)
        with (root / dispatch).open("xb") as spent:
            spent.write(head.encode())
            spent.flush()
            os.fsync(spent.fileno())
        if hasattr(os, "O_DIRECTORY"):
            fd = os.open(root, os.O_RDONLY | os.O_DIRECTORY)
            try:
                os.fsync(fd)
            finally:
                os.close(fd)
        fresh(queue, source)
        q.require(not (root / "halted").exists(), "Wave suspended")
        return cap["parameters"]


def save(queue, head, people_in_wave, replies):
    """Publish only attributable originals. A partial save cannot release the next wave."""
    paths = [LEDGER]
    with queue.transition() as (ledger, people, live):
        q.require(head == live and replies and set(replies) <= set(people_in_wave), "Unexpected head or reply")
        digests = set()
        for name, reply in replies.items():
            row = ledger["assignments"][name]
            source = load_slot(queue, Path(row["admission"]["path"]))
            q.require(name in source["people"] and source["session"] == row["session"]
                      and row["state"] == "dispatched" and reply["charge"] == head
                      and reply["execution"] == source["execution"] and reply["dispatch"] == row["dispatch"]
                      and reply["sha256"] not in digests and reply["outcome"] == "original-returned",
                      "Return not attributable to this dispatch")
            digests.add(reply["sha256"])
            row["dispatch_head"] = head
            parameters = {"prompt": queue.file(people[name]["prompt"]["path"]).read_bytes().decode("utf-8"),
                          "transparent_background": False}
            paths.extend(preserve(queue, Path(reply["original"]), name, row, parameters, reply))
        queue.save(ledger)
    return paths
