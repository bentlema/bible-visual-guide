"""Issue 21: deterministic engineering-only recovery policy; no scheduler or Git writes.

The caller must persist each proposed successor by trusted CAS, verify the
winning commit, and enforce the writer fence before any external side effect.
"""
import copy
import hashlib
import json

TASKS = {"000003", "000006"}
HOUR = 3600
MAX_RETRIES = 2


class RecoveryError(ValueError):
    pass


def require(ok, message):
    if not ok:
        raise RecoveryError(message)


def initial():
    return {"schema_version": 2, "revision": 0, "clock": 0, "operations": {}}


def key(task, original_run, original_start, head, action):
    require(task in TASKS, "Engineering tasks only")
    require(action in {"review", "engineering"}, "Unknown action")
    require((task, action) in {("000003", "engineering"), ("000006", "review")}, "Wrong task/action")
    require(isinstance(original_run, str) and original_run and type(original_start) is int
            and original_start >= 0, "Missing original invocation identity")
    require(isinstance(head, str) and len(head) == 40 and all(c in "0123456789abcdef" for c in head),
            "Require exact reviewed head")
    fields = ["bentlema/bible-visual-guide", task, original_run, original_start, head, action]
    return hashlib.sha256(json.dumps(fields, separators=(",", ":")).encode()).hexdigest()


def successor(state, revision, now):
    require(state["schema_version"] == 2 and state["revision"] == revision, "Stale state")
    require(type(now) is int and now >= state["clock"], "Clock rollback")
    s = copy.deepcopy(state)
    s.update(revision=revision+1, clock=now)
    return s


def observe(state, revision, now, *, task, original_run, original_start, head, action,
            current_head, run, start, status, backlog, published, writer_clear, delivery_clear):
    """Register evidence; never treats an old result as current.

    published must mean independently verified exact-head durable completion.
    writer_clear/delivery_clear require affirmative reconciliation, not a timeout.
    This fixture trusts these inputs; production must authenticate them.
    """
    op = key(task, original_run, original_start, head, action)
    s = successor(state, revision, now)
    require(type(start) is int and original_start <= start <= now and isinstance(run, str) and run,
            "Invalid current invocation")
    require(status in {"failed", "completed", "running", "overdue", "unknown"}, "Unknown status")
    if op not in s["operations"]:
        require(not any(r["task"] == task and
                        ((r["original_run"], r["original_start"]) == (original_run, original_start)
                         or any((a.get("run"), a.get("start")) == (original_run, original_start)
                                for a in r["attempts"])) for r in s["operations"].values()),
                "Invocation belongs to an existing lineage")
        s["operations"][op] = dict(task=task, head=head, action=action, original_run=original_run,
                                   original_start=original_start, attempts=[], phase="observing",
                                   held=False, alerted=False)
    row = s["operations"][op]
    if row["phase"] in {"done", "superseded", "blocked"}:
        return s, op
    last = row["attempts"][-1] if row["attempts"] else None
    expected = (last.get("run"), last.get("start")) if last else (original_run, original_start)
    clear = writer_clear is True and delivery_clear is True
    if row["phase"] == "intent":
        row.update(phase="blocked", reason="ambiguous scheduling intent")
    elif expected != (run, start):
        row.update(phase="blocked", reason="unmatched invocation", held=True)
    elif not (isinstance(current_head, str) and len(current_head) == 40
              and all(c in "0123456789abcdef" for c in current_head)
              and type(backlog) is bool and type(published) is bool):
        row.update(phase="blocked", reason="missing checkpoint evidence", held=True)
    elif status in {"unknown", "overdue"} or (status != "running" and not clear):
        row.update(phase="blocked", reason="writer or delivery unresolved", held=True)
    elif status == "running":
        if row["phase"] == "waiting":
            raise RecoveryError("Terminal invocation regressed")
        row.update(held=True)
    else:
        row.update(held=False, terminal=status)
        if current_head != head:
            row["phase"] = "superseded"
        elif published is True or backlog is False:
            row["phase"] = "done"
        elif len(row["attempts"]) >= MAX_RETRIES:
            row.update(phase="blocked", reason="retry limit")
        elif row["phase"] != "waiting":
            row.update(phase="waiting", next_retry=now + HOUR * 2**len(row["attempts"]))
    return s, op


def reserve(state, revision, now, op, *, current_head, writer_clear, delivery_clear, fence):
    s = successor(state, revision, now)
    row = s["operations"][op]
    require(row["phase"] == "waiting" and now >= row["next_retry"], "Not retryable now")
    require(current_head == row["head"] and writer_clear is True and delivery_clear is True,
            "Reconcile current head, delivery and writer before scheduling")
    require(len(row["attempts"]) < MAX_RETRIES, "Retry limit")
    require(isinstance(fence, str) and len(fence) == 64 and all(c in "0123456789abcdef" for c in fence),
            "Require unique fence fingerprint")
    require(not any(a["fence"] == fence for r in s["operations"].values() for a in r["attempts"]),
            "Fence reused")
    require(not any(r is not row and r["held"] for r in s["operations"].values()),
            "Another recovery active")
    row["attempts"].append({"number": len(row["attempts"])+1, "fence": fence, "intent_at": now})
    row.update(phase="intent", held=True)
    return s


def acknowledge(state, revision, now, op, *, fence, run, start):
    s = successor(state, revision, now)
    row = s["operations"][op]
    require(row["phase"] == "intent", "No live scheduling intent")
    a = row["attempts"][-1]
    require(a["fence"] == fence and isinstance(run, str) and run and type(start) is int
            and a["intent_at"] <= start <= now, "Unmatched acknowledgement")
    require(not any((r["original_run"], r["original_start"]) == (run, start) or
                    any((p.get("run"), p.get("start")) == (run, start) for p in r["attempts"])
                    for r in s["operations"].values()), "Invocation already recorded")
    a.update(run=run, start=start, acknowledged_at=now)
    row["phase"] = "scheduled"
    return s


def alert_once(state, revision, now, op):
    s = successor(state, revision, now)
    row = s["operations"][op]
    require(row["phase"] == "blocked" and not row["alerted"], "No new alert")
    row["alerted"] = True
    return s
