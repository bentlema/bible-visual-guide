"""Read-only verification of a single serial first portrait charge or save on main."""
import hashlib
import json
import re
import sys
import tempfile
from pathlib import Path

from jacob_trial import (BATCH_DEPENDENCIES, BATCH_SCOPE, FirstPortraitBatch, admission_records,
                         assigned_identities, review_scope)
from portrait_queue import BASE, LEDGER, MANIFEST, PortraitQueue, q, verify_decodable_original
from portrait_sibling_guard import blob, canonical, git, ledger, unique_keys, verify_group
import portrait_wave as wave

CHARGE = "Charge one foreground attempt for "
SAVE = "Preserve exact foreground original for "
CHARGED = set("id attempt dispatch worker session state authorized_at assigned_from execution_kind "
              "admission prompt profile profile_record_sha256".split())
SAVED = CHARGED | set("dispatch_head saved_at original image owner_review receipt".split())


def check_charge(queue, before, old, person, row, entry):
    require = q.require
    require(set(row) == CHARGED and row["state"] == "dispatched" and row["assigned_from"] == before,
            "Unexpected charge fields")
    require(row["worker"] == "foreground" and row["execution_kind"] == "independent-portrait-batch"
            and entry["reason"] == "missing-first-candidate" and person not in assigned_identities(old),
            "Not a new first portrait")
    require(all(row[k] == entry[k] for k in ("prompt", "profile", "profile_record_sha256")),
            "Prompt or profile differs from the reviewed manifest")
    for key in ("id", "attempt", "dispatch"):
        require(re.fullmatch("[a-f0-9]{32}", row[key]) and all(r.get(key) != row[key] for r in old.values()),
                "Invalid or reused " + key)
    path = Path(row["admission"]["path"])
    FirstPortraitBatch(path, (person,))
    require(queue.pin(path) == row["admission"], "Admission changed")
    source, review, pin = admission_records(queue, path)
    review_scope(source, review, pin, BATCH_SCOPE, row["session"])
    batch = FirstPortraitBatch(path, tuple(source["people"]), source["max_calls"])
    require(source["batch_id"] == path.parent.name and row["session"] == source["session"]
            and source["service_limit_reached"] is False
            and source["holds"] == {"A": "held", "B": "held", "C": "paused", "watchdog": "paused"}
            and source["manifest"] == queue.pin(MANIFEST)
            and source["implementation"] == [queue.pin(f) for f in BATCH_DEPENDENCIES],
            "Admission pins changed")
    prior = {k: v for k, v in old.items() if v.get("admission") == row["admission"]}
    require(set(prior) == set(batch.people[:len(prior)]) and all(r["state"] == "saved" for r in prior.values())
            and len(prior) < len(batch.people) and batch.people[len(prior)] == person,
            "Not the next admitted person")
    if not prior:
        data = blob(queue.root, before, str(LEDGER))
        require(source["ledger"] == {"path": str(LEDGER), "sha256": hashlib.sha256(data).hexdigest(),
                                     "bytes": len(data)}, "Admission ledger changed")
    start, end = (q.parse_time(source[key]) for key in ("observed_at", "expires_at"))
    require(start <= q.parse_time(row["authorized_at"]) < end and (end - start).total_seconds() <= 3600,
            "Charge outside admission window")


def check_save(queue, before, head, person, row):
    q.require(set(row) == SAVED and row["dispatch_head"] == before and row["owner_review"] == "pending"
              and row["execution_kind"] == "independent-portrait-batch", "Not a pending serial save")
    data = blob(queue.root, head, row["original"]["path"])
    oid = git(queue.root, "rev-parse", head + ":" + row["original"]["path"]).strip()
    q.require(oid not in git(queue.root, "ls-tree", "-r", "--format=%(objectname)", before).splitlines(),
              "Duplicate original")
    with tempfile.TemporaryDirectory() as tmp:
        image = Path(tmp) / "original"
        image.write_bytes(data)
        framed = q.image_info(image)
        q.require(canonical(framed) == canonical(row["image"]), "Image metadata differs")
        verify_decodable_original(data, framed)
    receipt = json.loads(blob(queue.root, head, row["receipt"]["path"]), object_pairs_hook=unique_keys)
    payload = {k: v for k, v in row.items() if k != "receipt"}
    payload.update(person_id=person, parameters={"prompt": queue.file(row["prompt"]["path"]).read_text(encoding="utf-8"),
                                               "transparent_background": False})
    for key in ("submitted_at", "returned_at", "provider_usage", "origin_url"):
        payload[key] = receipt[key]
    origin = f"https://github.com/bentlema/bible-visual-guide/commit/{before}"
    q.require(canonical(receipt) == canonical(payload)
              and receipt["origin_url"] in {origin, origin + "#dispatch-" + row["dispatch"]},
              "Receipt differs from charge, prompt or saved result")
    times = [q.parse_time(receipt[k]) for k in ("authorized_at", "submitted_at", "returned_at", "saved_at")]
    q.require(times == sorted(times), "Invalid generation chronology")


def validate(root, before, head):
    q.require(all(re.fullmatch("[a-f0-9]{40}", ref) for ref in (before, head))
              and q.git(root, "rev-parse", "HEAD") == head, "Expected checked out push head")
    subject = q.git(root, "log", "-1", "--format=%s", head)
    match = re.fullmatch(f"({CHARGE}|{SAVE}|{wave.CHARGE}|{wave.SAVE})([a-z0-9-]+(?: [a-z0-9-]+)*)", subject)
    q.require(match, "Unexpected portrait transaction subject")
    action, names = match.groups()
    targets = names.split()
    parallel = action in (wave.CHARGE, wave.SAVE)
    q.require(len(set(targets)) == len(targets) and (parallel or len(targets) == 1), "Invalid target count")
    queue = PortraitQueue(root, publication=lambda *_: head)
    with queue.transition() as (current, people, _):
        changes = {name: current["assignments"][name] for name in targets}
        verify_group(root, before, head, changes)
        old = ledger(root, before)["assignments"]
        existing = git(root, "ls-tree", "-r", "--name-only", "-z", before, str(BASE / "originals")).split(b"\0")
        if parallel:
            roster = wave.load_slot(queue, Path(changes[targets[0]]["admission"]["path"]))["parallel"]
            if action == wave.CHARGE:
                q.require(wave.plan(queue, roster, old) == targets, "Unexpected wave order")
            for name, row in changes.items():
                slot = next(s for s in roster if name in s["people"])
                q.require(row["session"] == slot["session"]
                          and Path(row["admission"]["path"]).parent.name == slot["batch_id"],
                          "Wrong wave assignment")
            for key in ("id", "attempt", "dispatch"):
                q.require(len({r[key] for r in changes.values()}) == len(targets), "Repeated wave identifier")
        if action == wave.SAVE:
            q.require(len({r["original"]["sha256"] for r in changes.values()}) == len(targets),
                      "Duplicate wave original")
        for person, row in changes.items():
            q.require(not any(p.startswith(f"{BASE}/originals/{person}.".encode()) for p in existing),
                      "An original already existed")
            if action in (CHARGE, wave.CHARGE):
                check_charge(queue, before, old, person, row, people[person])
                if not parallel:
                    source = admission_records(queue, Path(row["admission"]["path"]))[0]
                    q.require("parallel" not in source, "Cannot dispatch a parallel slot as a serial charge")
            else:
                check_save(queue, before, head, person, row)
    print("Verified", subject, head)


if __name__ == "__main__":
    validate(Path(__file__).resolve().parents[1], *sys.argv[1:])
