"""Checks for a reviewed foreground pair. The transport supplies the trusted review pin and peer identity."""
import hashlib
import hmac
import re

from jacob_trial import DEPENDENCIES, fresh
from portrait_queue import BASE, LEDGER, MANIFEST, q

PAIR_FILES = (*DEPENDENCIES, "scripts/portrait_batch_claimants.py", "scripts/portrait_pair_controller.py",
              "scripts/portrait_pair_transport.py", "scripts/portrait_sibling_guard.py", "scripts/portrait_pair_admission.py")
HOLDS = {"A": "held", "B": "held", "C": "paused", "watchdog": "paused"}
SCOPE = "two-worker-five-first-portraits"
ENVELOPE = BASE / "incidents/pair-trial-admission.json"


def check_controls(queue, source, live_controls):
    fresh(queue, source)
    q.require(live_controls["holds"] == source["holds"] == HOLDS
              and live_controls["service_limit_reached"] is False
              and source["service_limit_reached"] is False, "Trial controls changed")
    q.require(live_controls["executions"] == {slot: record["execution"] for slot, record in source["slots"].items()},
              "Receiving executions changed")


def bind_receiver(source, slot, observed_execution_id, secret):
    record = source["slots"][slot]
    q.require(observed_execution_id == record["execution"] and type(secret) is bytes and len(secret) == 32
              and hmac.compare_digest(hashlib.sha256(secret).hexdigest(), record["claimant_sha256"]),
              "Receiving execution or private capability differs")


def read_admission(queue, trusted_review_pin, live_controls):
    envelope = q.strict_json(queue.file(ENVELOPE))
    source_pin, review_pin = envelope["source_record"], envelope["review_record"]
    q.require(review_pin == trusted_review_pin, "Unexpected independent review")
    for pin in (source_pin, review_pin):
        path = pin["path"]
        q.require(re.fullmatch(r"production/portraits/incidents/[a-z0-9.-]+\.json", path)
                  and queue.pin(path) == pin and
                  q.git(queue.root, "rev-parse", "HEAD:" + path) ==
                  q.git(queue.root, "hash-object", "--no-filters", path), "Admission evidence changed")
    source = q.strict_json(queue.file(source_pin["path"]))
    review = q.strict_json(queue.file(review_pin["path"]))
    q.require(source["author"] == "bentlema" and source["kind"] == review["scope"] == SCOPE
              and review["source"] == source_pin and review["decision"] == "verified"
              and source["source_url"].startswith("https://github.com/bentlema/bible-visual-guide/")
              and review["review_url"].startswith("https://github.com/bentlema/bible-visual-guide/"),
              "Unverified pair admission")
    slots = source["slots"]
    q.require(set(slots) == {"first", "second"}, "Invalid pair slots")
    receivers = [s["execution"] for s in slots.values()]
    pins = [s["claimant_sha256"] for s in slots.values()]
    q.require(len(set(receivers)) == 2 and all(isinstance(x, str) and x.strip() for x in receivers)
              and len(set(pins)) == 2 and all(re.fullmatch("[a-f0-9]{64}", x) for x in pins)
              and review["reviewer"].strip() and review["reviewer"] not in [source["author"], *receivers],
              "Require independent review and distinct receivers")
    q.require(source["ledger"] == queue.pin(LEDGER) and source["manifest"] == queue.pin(MANIFEST)
              and source["implementation"] == [queue.pin(path) for path in PAIR_FILES],
              "Trial evidence differs from checkout")
    people = queue.manifest()
    rows = q.strict_json(queue.file(LEDGER))["assignments"]
    session = source["session"]
    q.require(type(session) is str and session.strip() and session not in [review["reviewer"], *receivers]
              and all(row.get("session") != session for row in rows.values())
              and "source_pin" not in source and "groups" not in source, "Invalid or previously consumed session")
    groups = [record["people"] for record in slots.values()]
    q.require(all(type(g) is list and len(g) == 5 for g in groups), "Expected two groups of five")
    names = set(groups[0] + groups[1])
    q.require(len(names) == 10 and names.isdisjoint(rows) and names <= people.keys()
              and all(people[n]["reason"] == "missing-first-candidate" for n in names), "Invalid first attempts")
    check_controls(queue, source, live_controls)
    return {**source, "source_pin": source_pin, "groups": {slot: record["people"] for slot, record in slots.items()}}
