"""Translate fresh private capacity evidence for the pinned portrait wave driver.

The number passed to prepare is the size of one eligible reservation. It never
represents a measurement of a hidden account balance. No image or network calls.
"""
import argparse
from datetime import datetime, timedelta, timezone
import json
from pathlib import Path
import sys

import portrait_four as wave
import run_lock
from series_protocol import parse, require


def count(value):
    require(type(value) is int and value >= 0, "Missing or invalid call count")
    return value


def headroom(limit):
    """A known ceiling with unknown consumption cannot establish headroom."""
    require(type(limit) is dict, "Incomplete lower limit")
    if set(limit) == {"remaining"}:
        return count(limit["remaining"])
    require(set(limit) == {"limit", "used"}, "Need verified usage for an absolute limit")
    return max(0, count(limit["limit"]) - count(limit["used"]))


def decide(evidence, width, now):
    fields = {"observed_at", "run_id", "guide", "native_tool", "service", "reconciled",
              "charged", "outstanding", "provider_remaining", "daily", "other"}
    require(type(evidence) is dict and set(evidence) == fields, "Incomplete capacity evidence")
    run_lock.scheduler_id(evidence["run_id"])
    run_lock.sha(evidence["guide"])
    require(timedelta(0) <= now - run_lock.utc(evidence["observed_at"]) <= timedelta(minutes=1),
            "Refresh native observations")
    require(evidence["native_tool"] == "image_gen__imagegen" and
            evidence["service"] == "no_restriction_observed", "Native tool unavailable or restricted")
    require(evidence["reconciled"] is True and count(evidence["outstanding"]) == 0,
            "Reconcile outstanding work and lower limits")
    require(type(width) is int and width in wave.MINIMUM, "Unsupported reservation width")
    bounds = {"run": 24 - count(evidence["charged"])}
    provider = evidence["provider_remaining"]
    if provider != "unreported":
        bounds["provider"] = count(provider)
    if evidence["daily"] != "none_reported":
        bounds["daily"] = headroom(evidence["daily"])
    require(type(evidence["other"]) is list, "Reconcile all other limits")
    for index, cap in enumerate(evidence["other"]):
        bounds[f"other-{index}"] = headroom(cap)
    for kind, left in bounds.items():
        require(left >= width, f"Insufficient {kind} capacity for this width")
    return dict(provider_remaining=provider, reservation_calls=width, charged=evidence["charged"])


def recorded_since(start):
    """A floor only. Other work and uncertain effects still count separately."""
    return sum(run_lock.utc(parse(path.read_bytes())["charged_at"]) >= start
               for path in Path("production/portraits").glob("*/charges/*.json"))


def prepare(scope, action, people, remaining, estimate, document):
    write = action == "charge"
    require(action in ("admit", "charge") and type(document) is dict and
            set(document) == ({"evidence", "lock"} if write else {"evidence"}),
            "Expected fresh evidence and a private lock check for charge")
    wave.protocol.book(scope)
    packet, rows = wave.producer.load(scope)
    observed = document["evidence"]
    now = datetime.now(timezone.utc)
    result = decide(observed, len(people), now)
    head = wave.git("rev-parse", "HEAD")
    require(head == observed["guide"], "Guide moved since capacity review")
    if write:
        # A caller cannot supply the clock. Check the same live lease used for
        # publication. This local check never replaces the remote write fence.
        lock = dict(document["lock"], now=now.isoformat())
        require(lock["phase"] == "pair" and lock["run_id"] == observed["run_id"]
                and lock["guide"] == head, "Wrong charge context")
        run_lock.propose(lock, "check")
        owner = run_lock.decode(lock["commit"])
        require(owner["guide"] == head and owner["publisher"] == lock["publisher"]
                and run_lock.utc(owner["heartbeat"]) <= run_lock.utc(observed["observed_at"]),
                "Refresh evidence under the current pair lock")
        start = run_lock.utc(owner["started"])
        require(result["charged"] >= recorded_since(start), "Reconcile all charges in this run")
        stop = min(start + timedelta(minutes=25),
                   run_lock.utc(owner["deadline"]))
        remaining = min(count(remaining), int((stop - datetime.now(timezone.utc)).total_seconds()))
    paths = wave.prepare(packet, rows, people, charged=result["charged"],
                         available=result["reservation_calls"], remaining=remaining,
                         estimate=estimate, write=write)
    return dict(result, action=action, paths=paths)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("scope")
    parser.add_argument("action", choices=("admit", "charge"))
    parser.add_argument("--remaining", required=True, type=int)
    parser.add_argument("--estimate", required=True, type=int)
    parser.add_argument("people", nargs="+")
    args = parser.parse_args()
    try:
        raw = sys.stdin.buffer.read(1024 * 1024 + 1)
        require(len(raw) <= 1024 * 1024, "Oversized evidence")
        result = prepare(**vars(args), document=parse(raw))
    except (KeyError, ValueError, AttributeError, TypeError, OSError, OverflowError, RecursionError) as exc:
        # Do not echo raw JSON, private scheduler or lock data in diagnostics.
        reason = str(exc) if type(exc) is ValueError and str(exc).startswith((
            "Insufficient ", "Reconcile ", "Refresh ", "Native tool ", "Missing or invalid call count",
            "Need verified usage", "Incomplete capacity evidence")) else "Invalid evidence, lock or wave"
        print(json.dumps(dict(action="hold", reason=reason)))
        return 2
    print(json.dumps(result))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
