"""Pure private-ref transition proposals. No connector, writes, credentials or retries."""
from datetime import datetime, timedelta, timezone
import json
import re
import sys
import uuid

from coordinator_lock import transition, SEED

TASK = "6b19dc5206308190830b9d8105f9201a"
TREE = "31d775942546ff230307513f5f0cb33546018d99"
V2 = "000003 v2 "
PREFIX = "000003 v3 "
CLOCK = ("task", "run", "token", "started", "deadline", "slot")
FIELDS = {"task", "run", "token", "started", "deadline", "heartbeat", "state",
          "phase", "transaction", "guide", "publisher", "parent"}
PHASES = {"preflight", "pair", "read", "slot", "metadata", "closeout"}


def require(ok, message="Uncertain lock. Stop and reconcile."):
    if not ok:
        raise ValueError(message)


def utc(value):
    stamp = datetime.fromisoformat(value.replace("Z", "+00:00"))
    require(stamp.utcoffset() == timedelta(0))
    return stamp


def sha(x):
    require(isinstance(x, str) and re.fullmatch("[0-9a-f]{40}", x))
    return x


def identifier(x):
    require(str(uuid.UUID(x, version=4)) == x)
    return x


def scheduler_id(x):
    # Authenticated task history, not a UUID version, identifies the occurrence.
    require(str(uuid.UUID(x)) == x)
    return x


def clean(bundle):
    # Only use fresh, authenticated reconciliation evidence from both repositories.
    proof = bundle["proof"]
    require(proof["history_complete"] is True and proof["checkpoints_verified"] is True
            and all(proof[k] == [] for k in ("unresolved", "active_jobs", "divergent_stages"))
            and all(proof[k] == bundle[k] for k in ("guide", "publisher")),
            "Unconfirmed quiescence. Preserve owner and transaction evidence.")


def encode(data):
    return (PREFIX if "slot" in data else V2) + json.dumps(data, sort_keys=True, separators=(",", ":"))


def limit(start, slot):
    return min(start + timedelta(minutes=27), utc(slot) + timedelta(hours=1))


def validate(d):
    fields = FIELDS | {"slot", "closing"} if "slot" in d else FIELDS
    require(set(d) == fields and d["task"] == TASK and d["phase"] in PHASES
            and d["state"] in ("idle", "busy", "released"))
    identifier(d["token"])
    require(scheduler_id(d["run"]) != d["token"])
    if "slot" in d:
        require(type(d["closing"]) is bool and d["slot"]
                and utc(d["slot"]).isoformat() == d["slot"])
        require(utc(d["deadline"]) == limit(utc(d["started"]), d["slot"]))
    for field in ("guide", "publisher", "parent"):
        sha(d[field])
    require(re.fullmatch(r"[a-z0-9][a-z0-9-]{0,119}", d["transaction"]))
    start, deadline = utc(d["started"]), utc(d["deadline"])
    require(start <= utc(d["heartbeat"]) and start < deadline <= start + timedelta(minutes=27))


def decode(commit):
    head = sha(commit["sha"])
    require(commit["tree"]["sha"] == TREE and head != SEED and len(commit["parents"]) == 1)
    parent = sha(commit["parents"][0]["sha"])
    require(head != parent)
    if not commit["message"].startswith((V2, PREFIX)):
        return None
    data = json.loads(commit["message"][len(PREFIX):])
    validate(data)
    require(encode(data) == commit["message"] and data["parent"] == parent)
    return data


def slot_of(row):
    require(row.get("scheduled_for"), "Missing scheduler slot")
    return utc(row["scheduled_for"]).isoformat()


def acquisition(head):
    """Walk authenticated parent objects back to this occurrence's first idle."""
    leaf = decode(head)
    require(leaf is not None and leaf.get("slot"), "No immutable scheduled slot")
    child, first = leaf, head
    seen = {head["sha"]}
    for parent in head.get("lineage", []):
        require(parent["sha"] == child["parent"] and parent["sha"] not in seen)
        seen.add(parent["sha"])
        prior = decode(parent)
        require(prior is not None and all(prior[k] == leaf[k] for k in CLOCK)
                and utc(prior["heartbeat"]) <= utc(child["heartbeat"])
                and (not prior["closing"] or child["closing"]),
                "Broken ownership lineage")
        if child["state"] == "released":
            require(prior["state"] == "idle" and child["phase"] == "closeout"
                    and child["transaction"] == "none")
        elif prior["state"] == "idle":
            require(child["state"] == "busy" and not prior["closing"]
                    and child["phase"] in {"pair", "slot", "read", "metadata"}
                    and child["transaction"] != "none")
        else:
            require(prior["state"] == "busy" and child["phase"] == prior["phase"]
                    and child["transaction"] == prior["transaction"])
        if prior["state"] == "idle":
            require(all(prior[k] == child[k] for k in ("guide", "publisher")))
        child, first = prior, parent
    require(child["state"] == "idle" and child["phase"] == "preflight"
            and child["transaction"] == "none" and not child["closing"]
            and child["parent"] not in seen
            and utc(child["heartbeat"]) < utc(child["deadline"]) - timedelta(minutes=3),
            "Missing acquisition")
    require(utc(first["committed_at"]).replace(microsecond=0) >=
            utc(child["heartbeat"]).replace(microsecond=0),
            "Lock predates acquisition")
    base = head["boundary"]
    require(base["sha"] == child["parent"])
    before = decode(base)
    if before is None:
        transition(base, "acquire", child["token"])  # JS verifies the paired v1 release.
    else:
        require(before["run"] != child["run"] and before["token"] != child["token"]
                and before.get("slot") != child["slot"]
                and utc(before["heartbeat"]) <= utc(child["heartbeat"])
                and (before["state"] == "released" or
                     (before["state"] == "idle" and
                      all(before[k] == child[k] for k in ("guide", "publisher")))),
                "Unverified acquisition boundary")
    return child, utc(first["committed_at"])


def reconcile_clock(commit, owner, row, runs):
    """An authenticated later observation can only narrow existing authority."""
    require(row["id"] == owner["run"])
    if "slot" in owner:
        require(slot_of(row) == owner["slot"], "Scheduled slot changed")
    observed, original = utc(row["started_at"]), utc(owner["started"])
    if observed == original:
        return False
    first, published = acquisition(commit)
    require(original < observed <= utc(owner["deadline"])
            and utc(first["heartbeat"]) < observed and published < observed.replace(microsecond=0),
            "Unconfirmed change to scheduler start")
    end = utc(row["completed_at"]) if row.get("completed_at") else None
    for other in runs:
        if other["id"] == row["id"]:
            continue
        require(slot_of(other) != owner["slot"], "Conflicting scheduled occurrence")
        if end and utc(other["started_at"]) > end:
            continue
        require(other["recorded_status"] in ("completed", "failed", "no_update")
                and other.get("completed_at")
                and utc(other["started_at"]) <= utc(other["completed_at"]) < original,
                "Overlapping or unknown occurrence")
    return True


def propose(bundle, action):
    commit = bundle["commit"]
    prior = decode(commit)
    head = commit["sha"]
    task = bundle["task"]
    run, token = scheduler_id(bundle["run_id"]), identifier(bundle["token"])
    require(task["id"] == TASK and task["is_enabled"] is True and run != token)
    runs = task["run_details"]["run_history"]["runs"]
    lookup = {r["id"]: r for r in runs}
    require(len(lookup) == len(runs) and run in lookup)
    current = lookup[run]
    require([r["id"] for r in runs if r["recorded_status"] == "in_progress"] == [run]
            and current["completed_at"] is None, "Cannot prove a sole current occurrence")
    start, now = utc(current["started_at"]), utc(bundle["now"])
    require(now >= start)
    slot = slot_of(current)
    require(sum(slot_of(r) == slot for r in runs) == 1, "Ambiguous scheduler slot")
    deadline = limit(start, slot)
    closing = False
    guide, publisher = sha(bundle["guide"]), sha(bundle["publisher"])
    phase, tx = bundle["phase"], bundle["transaction"]
    if action in ("acquire", "recover"):
        require(now < min(start + timedelta(minutes=24), deadline - timedelta(minutes=3)))
        if action == "acquire":
            if prior is None:
                # Only the legacy release validated against its paired acquisition by the reader.
                transition(commit, "acquire", token)
            else:
                require(prior["state"] == "released")
        else:
            require(prior is not None and prior["state"] == "idle", "Busy or unbound owner")
            require(prior["run"] in lookup and prior["guide"] == guide and prior["publisher"] == publisher)
            old = lookup[prior["run"]]
            require(old["recorded_status"] in ("completed", "failed") and old.get("completed_at")
                    and utc(old["started_at"]) <= utc(old["completed_at"])
                    and utc(prior["heartbeat"]) <= utc(old["completed_at"]) < start,
                    "No authoritative earlier termination")
            reconcile_clock(commit, prior, old, runs)
            clean(bundle)
        if prior:
            require(slot != prior.get("slot"), "Duplicate scheduled slot")
            require(run != prior["run"] and token != prior["token"] and utc(prior["heartbeat"]) <= now)
        state, phase, tx = "idle", "preflight", "none"
    else:
        require(prior is not None and prior["state"] != "released" and bundle["owned_sha"] == head
                and token == prior["token"] and run == prior["run"] and "slot" in prior
                and utc(prior["heartbeat"]) <= now,
                "Ownership changed or previous readback missing")
        drift = reconcile_clock(commit, prior, current, runs)
        start, deadline = utc(prior["started"]), utc(prior["deadline"])
        closing = prior["closing"] or drift or action == "release"
        require(not closing or action in ("idle", "release"),
                "Closeout only. No new side effects or clock reset")
        if action == "check":
            require(prior["state"] == "busy" and phase == prior["phase"]
                    and tx == prior["transaction"] and now < deadline,
                    "No live transaction fence")
            return dict(owned_sha=head, deadline=prior["deadline"], action="check")
        if action == "begin":
            require(prior["state"] == "idle" and phase in {"pair","slot","read","metadata"} and tx != "none")
            require(prior["guide"] == guide and prior["publisher"] == publisher, "Reconcile changed heads")
            budget = 25 if phase == "pair" else 27
            require(now < min(deadline, start + timedelta(minutes=budget)) - timedelta(minutes=3))
            state = "busy"
        elif action in ("heartbeat", "idle"):
            require(prior["state"] == "busy" and tx == prior["transaction"] and phase == prior["phase"])
            state = "busy"
            if action == "idle":
                clean(bundle)
                state = "idle"
        else:
            require(action == "release" and prior["state"] == "idle"
                    and guide == prior["guide"] and publisher == prior["publisher"])
            state, phase, tx = "released", "closeout", "none"
    data = dict(task=TASK, run=run, token=token, slot=slot, closing=closing, started=start.isoformat(),
                deadline=deadline.isoformat(), heartbeat=now.isoformat(), state=state,
                phase=phase, transaction=tx, guide=guide, publisher=publisher, parent=head)
    validate(data)
    return dict(parent_sha=head, tree_sha=TREE, message=encode(data))


if __name__ == "__main__":
    document = json.load(sys.stdin)
    document["now"] = datetime.now(timezone.utc).isoformat()
    print(json.dumps(propose(document, sys.argv[1])))
