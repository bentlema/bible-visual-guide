"""Read-only policy for finishing a pre-staged roster rotation after a restart.

Never acquire the old owner or accept a caller-supplied old token. No generic
busy recovery. Only auditRosterStages + an independent full survey can supply
the private evidence. The connector must enforce leases and read back each write.
"""
from datetime import datetime, timedelta, timezone
import json
from pathlib import Path
import re
import sys

from run_lock import (TASK, TREE, acquisition, clean, decode, encode, limit,
                      reconcile_clock, require, scheduler_id, sha, slot_of, utc, validate)


def validate_rotation(report):
    """Run on the clean guide head, including full-history release and scope checks."""
    import portrait_continuity
    import portrait_four
    import review_backlog
    import series_producer as producer
    import series_sheet
    import transaction_recovery as recovery
    from series_policy import Packet

    git = producer.git
    head, base = report["guideHead"], report["guideBase"]
    require(recovery.current_head() == head and git("show", "-s", "--format=%P", head) == base
            and git("rev-parse", head + ":" + producer.ACTIVE) == sha(report["manifestBlob"]))
    old = producer.parse(git("show", base + ":" + producer.ACTIVE).encode())
    prior = [Packet(item["scope"], old) for item in old["packets"]]
    require(prior)
    for packet in prior:
        require(review_backlog.progress(packet) == (8, 8, True), "Unfinished prior roster")
        series_sheet.check_plan(packet, producer.parse((Path(packet.KEYS) / "asset-plan.json").read_bytes()))
        review_backlog.review(Path(packet.KEYS))
    review_backlog.backlog()
    manifest = producer.parse(Path(producer.ACTIVE).read_bytes())
    scopes = [item["scope"] for item in manifest["packets"]]
    require(scopes and scopes == report["scopes"])
    current = []
    for scope in scopes:
        packet, rows = producer.load(scope)
        portrait_continuity.check(scope)
        portrait_four.eligible(packet, rows)
        require(portrait_four.audit(packet, rows)[:2] == (0, 0)
                and not git("rev-list", "-1", base, "--", packet.BASE, packet.KEYS),
                "Spent or previously prepared roster")
        current.append(packet)
    requests = recovery.guide_requests_many(prior + current)
    require(all(set(requests[p.SCOPE]) == set(range(18)) for p in prior)
            and all(not requests[p.SCOPE] for p in current) and recovery.current_head() == head,
            "Outstanding or missing requests")


def busy_chain(commit):
    # While CI runs, heartbeats can legitimately report the new guide head.
    # Walk back to begin. Never use a heartbeat as the original base.
    revisions = [commit] + commit["lineage"]
    chain = []
    for revision in revisions[int(decode(commit)["state"] == "idle"):]:
        row = decode(revision)
        if row["state"] != "busy":
            break
        require(not row["closing"])
        chain.append((revision, row))
    require(chain)
    return list(reversed(chain))


def terminal(bundle):
    """Check the *original* busy transaction even when recovering a closing idle."""
    commit, task, now = bundle["commit"], bundle["task"], utc(bundle["now"])
    require(task["id"] == TASK and task["is_enabled"] is True
            and commit["sha"] == sha(bundle["expected_lock"]))
    acquisition(commit)
    tip = decode(commit)
    require(tip["phase"] == "metadata" and tip["state"] in ("busy", "idle")
            and tip["closing"] == (tip["state"] == "idle")
            and utc(tip["heartbeat"]) <= now)
    leaf = commit if tip["state"] == "busy" else commit["lineage"][0]
    busy = decode(leaf)
    require(busy["state"] == "busy" and not busy["closing"]
            and leaf["sha"] == sha(bundle["busy_sha"])
            and busy["transaction"] == bundle["transaction"]
            and re.fullmatch(r"[a-z0-9-]+-rosters-" + busy["run"][:8], busy["transaction"]),
            "Not an identified roster transaction")
    runs = task["run_details"]["run_history"]["runs"]
    index = {scheduler_id(row["id"]): row for row in runs}
    require(len(index) == len(runs) == len({slot_of(row) for row in runs}))
    old = index[busy["run"]]
    require(old == bundle["terminal_row"]
            and old["recorded_status"] in ("completed", "failed") and old.get("completed_at")
            and reconcile_clock(commit, busy, old, runs), "No authenticated terminal restart")
    published = None
    for revision in reversed([commit] + commit["lineage"]):
        stamp = utc(revision["committed_at"])
        require(utc(decode(revision)["heartbeat"]).replace(microsecond=0) <= stamp <= now
                and (not published or published <= stamp), "Unordered lock publication")
        published = stamp
    end = utc(old["completed_at"])
    require(utc(busy["heartbeat"]) <= utc(old["started_at"]) <= end <= now
            and utc(leaf["committed_at"]) < utc(old["started_at"]).replace(microsecond=0), "Late busy effect")
    if tip["state"] == "idle":
        require(end <= utc(tip["heartbeat"]), "Not a terminal repair checkpoint")
    # Require every intervening occurrence and the preceding scheduler row.
    slots = sorted((utc(slot_of(row)), row["id"]) for row in runs)
    i = slots.index((utc(busy["slot"]), busy["run"]))
    require(i > 0 and all(b[0] - a[0] == timedelta(hours=1)
                          for a, b in zip(slots[i-1:], slots[i:])), "Scheduler history gap")
    last = None
    for _, key in slots:
        row = index[key]
        start = utc(busy["started"] if key == busy["run"] else row["started_at"])
        require(last is None or last < start, "Overlapping occurrence")
        if row["recorded_status"] == "in_progress":
            require(key == slots[-1][1] and row["completed_at"] is None)
        else:
            require(row["recorded_status"] in ("completed", "failed", "no_update") and row.get("completed_at"))
            last = utc(row["completed_at"])
            require(start <= last <= now)
    return tip, busy_chain(commit)[0][1], old, index


def successor(bundle, old, index):
    """No use of wall time, old ownership data or an idle ref as a takeover grant."""
    current = index[scheduler_id(bundle["run_id"])]
    require([k for k, r in index.items() if r["recorded_status"] == "in_progress"] == [current["id"]]
            and current["completed_at"] is None and utc(current["scheduled_for"]) > utc(old["scheduled_for"])
            and current["started_at"] == bundle["entry_start"]
            and slot_of(current) == utc(bundle["entry_slot"]).isoformat())
    start = utc(current["started_at"])
    require(utc(old["completed_at"]) < start <= utc(bundle["now"])
            < limit(start, slot_of(current)) - timedelta(minutes=3), "Insufficient closeout time")


def evidence(bundle, busy, old):
    r = bundle["audit"]
    clean(bundle)
    require(bundle["proof"]["rotation"] == dict(transaction=busy["transaction"],
             busy_sha=bundle["busy_sha"], candidate=sha(r["candidate"]),
             manifest=sha(r["manifestBlob"]), scopes=r["scopes"]),
            "Survey does not cover this exact staged transaction")
    require(r["advisory_only"] is True and r["transaction"] == busy["transaction"]
            and r["guideBase"] == busy["guide"] and r["publisherBase"] == busy["publisher"]
            and r["guideHead"] == sha(bundle["guide"]) != busy["guide"]
            and r["publisherHead"] == sha(bundle["publisher"])
            and sha(r["candidate"]) == bundle["candidate"] != busy["publisher"]
            and r["landed"] is (bundle["publisher"] == r["candidate"])
            and (r["landed"] or bundle["publisher"] == busy["publisher"]))
    commit = bundle["commit"]
    chain = busy_chain(commit)
    leaf = chain[0][0]
    rank = 0
    allowed = [(busy["guide"], busy["publisher"]), (bundle["guide"], busy["publisher"])]
    if r["landed"]:
        allowed.append((bundle["guide"], bundle["publisher"]))
    for revision, observed in chain:
        current = allowed.index((observed["guide"], observed["publisher"]))
        require(current >= rank and (not current or utc(revision["committed_at"]) >= utc(r["guidePushed"])),
                "Conflicting intermediate heads")
        rank = current
    for side in ("guide", "publisher"):
        require(utc(leaf["committed_at"]) < utc(r[side + "Created"]) <= utc(r[side + "StageStarted"])
                <= utc(r["guidePushed"]) < utc(old["started_at"]).replace(microsecond=0),
                "Candidate outside the original transaction")
    jobs = [r[k] for k in ("guideStageRun", "publisherStageRun", "guideGuardRun", "guideValidationRun")]
    if r["landed"]:
        jobs.append(r["publisherGuardRun"])
    require(all(type(j) is int and j > 0 for j in jobs) and len(set(jobs)) == len(jobs))
    validate_rotation(r)


def finish(bundle, tip, busy, old):
    """The sole possible main write is the already checked publisher fast-forward."""
    evidence(bundle, busy, old)
    r = bundle["audit"]
    if not r["landed"]:
        require(tip["state"] == "busy")
        return dict(branch_name="main", expected_sha=busy["publisher"], sha=r["candidate"], force=False)
    # Preserve immutable historical owner fields only as audit data. No owner
    # action, work permission, new start or extended deadline is produced.
    data = dict(tip, closing=True, heartbeat=bundle["now"], parent=bundle["commit"]["sha"])
    if tip["state"] == "busy":
        data.update(state="idle", guide=bundle["guide"], publisher=bundle["publisher"])
    else:
        require(all(tip[key] == bundle[key] for key in ("guide", "publisher")))
        data.update(state="released", transaction="none", phase="closeout")
    validate(data)
    return dict(parent_sha=data["parent"], tree_sha=TREE, message=encode(data))


def propose(bundle):
    tip, busy, old, index = terminal(bundle)
    successor(bundle, old, index)
    proposal = finish(bundle, tip, busy, old)
    action = "promote" if "branch_name" in proposal else "idle" if tip["state"] == "busy" else "release"
    require(action == bundle["action"], "Reconcile the observed step before continuing")
    return proposal


if __name__ == "__main__":
    document = json.load(sys.stdin)
    document["now"] = datetime.now(timezone.utc).isoformat()
    print(json.dumps(propose(document)))
