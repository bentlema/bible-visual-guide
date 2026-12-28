"""Correlate completed scheduler windows with durable guide activity. Never a release gate."""
from datetime import datetime, timezone
from pathlib import Path
import json
import re
import subprocess
import sys

from review_backlog import read, ACTIVE, lanes, progress, backlog
from run_lock import TASK, utc, require, decode, reconcile_clock

# Requests indicate activity, not successful readback. Count only distinct single-file
# additions on the main first-parent history, never a branch, handoff or a trial.
PATTERNS = {
    "original_receipts": r"production/portraits/[^/]+/receipts/[^/]+\.json",
    "sheet_receipts": r"production/portraits/keys/[^/]+/receipt\.json",
    "sheet_plans": r"production/portraits/keys/[^/]+/asset-plan\.json",
    "verification_requests": r"publication/production-verification-requests/[^/]+\.json",
}


def events(since):
    out = subprocess.check_output(["git", "--no-replace-objects", "log", "--first-parent",
        "--no-merges", "--diff-filter=A", "--no-renames", "--name-only", "--format=TIME:%ct",
        "--since-as-filter=@" + str(int(since.timestamp())), "HEAD", "--",
        "publication/production-verification-requests", "production/portraits"], text=True)
    for line in out.splitlines():
        if line.startswith("TIME:"):
            stamp = datetime.fromtimestamp(int(line[5:]), timezone.utc)
        for name, pattern in PATTERNS.items():
            if re.fullmatch(pattern, line):
                yield stamp, name


def summarize(task, pending, history=events):
    require(task["id"] == TASK)
    runs = task["run_details"]["run_history"]["runs"]
    require(len(runs) == len({r["id"] for r in runs}))
    # Optional authenticated v3 snapshot, never a caller-supplied start override.
    commit = task.get("clock_commit")
    owner = decode(commit) if commit else None
    windows = []
    for r in runs:
        if r["recorded_status"] == "in_progress":
            continue
        if not r.get("started_at") or not r.get("completed_at"):
            return dict(state="insufficient_history")
        a, b = utc(r["started_at"]), utc(r["completed_at"])
        require(a <= b)
        observed = a
        if (owner and owner["run"] == r["id"] and owner.get("slot")
                and reconcile_clock(commit, owner, r, runs)):
            require(utc(owner["heartbeat"]) <= b)
            a = utc(owner["started"])
        windows.append((a, b, r["recorded_status"], observed, r["id"]))
    windows = sorted(windows, reverse=True)[:6]
    if not windows:
        return dict(state="insufficient_history")
    require(all(x[0] > y[1] for x,y in zip(windows, windows[1:])), "Overlapping occurrences")
    log = list(history(windows[-1][0]))
    rows, streak = [], 0
    for i, (start, end, status, observed, run_id) in enumerate(windows):
        counts = {k: 0 for k in PATTERNS}
        for when, name in log:
            if start.replace(microsecond=0) <= when <= end:
                counts[name] += 1
        row = dict(run_id=run_id, start=start.isoformat(), scheduler=status,
                   elapsed_seconds=round((end - start).total_seconds()), **counts)
        if start != observed:
            row["scheduler_start"] = observed.isoformat()
        if i + 1 < len(windows):
            gap = sum(windows[i + 1][1] < when < start.replace(microsecond=0)
                      for when, _ in log)
            if gap:
                row["unattributed_events_before_start"] = gap
        if not any(counts.values()) and len(rows) == streak and "unattributed_events_before_start" not in row:
            streak += 1
        rows.append(row)
    level = "idle" if not pending else ("alert" if streak >= 2 else "watch" if streak else "activity")
    if pending and any("unattributed_events_before_start" in row for row in rows):
        level = "alert"
    return dict(state=level, consecutive_windows_without_activity=streak, windows=rows)


if __name__ == "__main__":
    task = json.load(sys.stdin)
    work = lanes(read(Path(ACTIVE)), progress)
    status = summarize(task, any(work.values()))
    status.update(work=work, pending_owner_sheets=len(backlog()), advisory_only=True)
    print(json.dumps(status, indent=2))
