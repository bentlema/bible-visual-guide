"""Pure private-ref transition proposals. No connector, writes, credentials or retries."""
from datetime import datetime, timedelta, timezone
import json
import re
import sys
import uuid

from coordinator_lock import transition, SEED

TASK = "6b19dc5206308190830b9d8105f9201a"
TREE = "31d775942546ff230307513f5f0cb33546018d99"
PREFIX = "000003 v2 "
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
    return PREFIX + json.dumps(data, sort_keys=True, separators=(",", ":"))


def validate(d):
    require(set(d) == FIELDS and d["task"] == TASK and d["phase"] in PHASES
            and d["state"] in ("idle", "busy", "released"))
    identifier(d["token"])
    scheduler_id(d["run"])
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
    if not commit["message"].startswith(PREFIX):
        return None
    data = json.loads(commit["message"][len(PREFIX):])
    validate(data)
    require(encode(data) == commit["message"] and data["parent"] == parent)
    return data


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
    deadline = start + timedelta(minutes=27)
    if current.get("scheduled_for"):
        deadline = min(deadline, utc(current["scheduled_for"]) + timedelta(hours=1))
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
                    and utc(old["started_at"]) == utc(prior["started"])
                    and utc(prior["heartbeat"]) <= utc(old["completed_at"]) < start,
                    "No authoritative earlier termination")
            clean(bundle)
        if prior:
            require(run != prior["run"] and token != prior["token"] and utc(prior["heartbeat"]) <= now)
        state, phase, tx = "idle", "preflight", "none"
    else:
        require(prior is not None and prior["state"] != "released" and bundle["owned_sha"] == head
                and token == prior["token"] and run == prior["run"] and start == utc(prior["started"])
                and deadline == utc(prior["deadline"]) and utc(prior["heartbeat"]) <= now,
                "Ownership changed or previous readback missing")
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
    data = dict(task=TASK, run=run, token=token, started=start.isoformat(),
                deadline=deadline.isoformat(), heartbeat=now.isoformat(), state=state,
                phase=phase, transaction=tx, guide=guide, publisher=publisher, parent=head)
    validate(data)
    return dict(parent_sha=head, tree_sha=TREE, message=encode(data))


if __name__ == "__main__":
    document = json.load(sys.stdin)
    document["now"] = datetime.now(timezone.utc).isoformat()
    print(json.dumps(propose(document, sys.argv[1])))
