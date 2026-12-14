"""Run the finite issue-21 trial from one uninterrupted foreground session."""
import argparse
from dataclasses import dataclass
import hashlib
import json
import secrets
import sys
from pathlib import Path

from bilhah_foreground import check_capacity
from portrait_queue import BASE, LEDGER, MANIFEST, REPO, SLUG, PortraitQueue, q, verify_decodable_original

PEOPLE = ("zilpah", "reuben", "simeon")
ADMISSION = BASE / "incidents/jacob-trial-admission.json"
SCRIPT = "scripts/jacob_trial.py"
DEPENDENCIES = (SCRIPT, "scripts/bilhah_foreground.py", "scripts/portrait_queue.py", "scripts/queue.py")
BATCH_ROOT = BASE / "incidents/batches"
BATCH_SCOPE = "one-worker-first-portrait-batch"
BATCH_DEPENDENCIES = (*DEPENDENCIES, "scripts/portrait_batch.py")


@dataclass(frozen=True)
class FirstPortraitBatch:
    admission: Path
    people: tuple
    max_calls: int = 5

    def __post_init__(self):
        q.require(isinstance(self.admission, Path) and self.admission.name == "admission.json"
                  and self.admission.parent.parent == BATCH_ROOT
                  and SLUG.fullmatch(self.admission.parent.name), "Require a unique batch admission directory")
        q.require(type(self.max_calls) is int and 1 <= self.max_calls <= 10
                  and isinstance(self.people, tuple) and 1 <= len(self.people) <= self.max_calls
                  and all(isinstance(person, str) and SLUG.fullmatch(person) for person in self.people)
                  and len(self.people) == len(set(self.people)), "Require distinct IDs within the finite batch limit")


def assigned_identities(rows):
    """Any historical attempt, including a versioned row, excludes a new first attempt."""
    return set(rows) | {row["person_id"] for row in rows.values() if row.get("person_id")}


def existing_original_ids(queue):
    # Match preserve()'s person + ".*" guard before spending a new call, including orphan returns.
    return {path.name.split(".", 1)[0] for path in queue.file(BASE / "originals").glob("*.*")}


CORRECTION = BASE / "incidents/simeon-v2-admission.json"
PROPOSAL = BASE / "keys/jacob-household-trial/simeon-v2-proposal.json"
PROPOSAL_COMMIT = "c57870b0845a0a0f77a878400b37207b9db37f5d"


def correction_entry(queue, rows):
    # Bind all four inputs to the immutable proposal Mark reviewed.
    proposal = q.strict_json(queue.file(PROPOSAL))
    q.require(q.git(queue.root, "rev-parse", PROPOSAL_COMMIT + ":" + str(PROPOSAL))
              == q.git(queue.root, "hash-object", str(PROPOSAL)), "Proposal changed")
    for key in ("profile", "prompt", "prior_original", "comparison_original"):
        pin = proposal[key]
        q.require(queue.pin(pin["path"]) == pin, "Correction input changed")
    for person, key in (("simeon", "prior_original"), ("reuben", "comparison_original")):
        row = rows[person]
        q.require(row["state"] == "saved" and row["original"] == proposal[key]
                  and queue.pin(row["receipt"]["path"]) == row["receipt"], "Historical row changed")
    return {"profile": proposal["profile"], "prompt": proposal["prompt"],
            "profile_record_sha256": proposal["profile"]["sha256"]}


def admission_records(queue, path):
    envelope = q.strict_json(queue.file(path))
    source_pin, review_pin = (envelope[k] for k in ("source_record", "review_record"))
    records = []
    for pin in (source_pin, review_pin):
        q.require(pin["path"].startswith(str(BASE) + "/") and queue.pin(pin["path"]) == pin,
                  "Evidence pin changed")
        q.git(queue.root, "cat-file", "-e", "HEAD:" + pin["path"])
        records.append(q.strict_json(queue.file(pin["path"])))
    return *records, source_pin


def review_scope(source, review, source_pin, scope, session):
    q.require(source["kind"] == review["scope"] == scope
              and source["author"] == "bentlema" and source["source_url"].startswith("https://")
              and review["source"] == source_pin and review["decision"] == "verified"
              and review["reviewer"].strip() and review["reviewer"] not in (source["author"], session)
              and review["review_url"].startswith("https://"), "Missing independently reviewed admission")


def admission(queue, session, secret, correction=False, batch=None):
    path = batch.admission if batch else CORRECTION if correction else ADMISSION
    source, review, source_pin = admission_records(queue, path)
    scope = BATCH_SCOPE if batch else "one-simeon-v2-correction" if correction else "one-worker-three-first-portraits"
    if correction:
        q.require(source["authority"] == "Sentinel_b8e91405bd108191a5fb5bab43064fc8"
                  and source["proposal"] == queue.pin(PROPOSAL), "Wrong owner authorization")
    if batch:
        q.require(source["batch_id"] == batch.admission.parent.name
                  and type(source["max_calls"]) is int and source["max_calls"] == batch.max_calls,
                  "Reviewed batch identity or call limit differs")
    review_scope(source, review, source_pin, scope, session)
    q.require(session and source["session"] == session and len(secret) == 32
              and hashlib.sha256(secret).hexdigest() == source["claimant_sha256"]
              and source["people"] == (list(batch.people) if batch else ["simeon-v2"] if correction else list(PEOPLE))
              and source["ledger"] == queue.pin(LEDGER)
              and source["manifest"] == queue.pin(MANIFEST)
              and source["implementation"] == [queue.pin(path) for path in (BATCH_DEPENDENCIES if batch else DEPENDENCIES)]
              and source["holds"] == {"A": "held", "B": "held", "C": "paused", "watchdog": "paused"},
              "Admission scope, claimant, pins or holds differ")
    return source


def fresh(queue, source):
    observed, expires = [q.parse_time(source[k]) for k in ("observed_at", "expires_at")]
    q.require(observed <= q.parse_time(queue.now()) < expires
              and (expires - observed).total_seconds() <= 3600, "Trial admission expired")


def publish(queue, base, paths, message, exchange):
    git = lambda *args: q.git(queue.root, *args)
    git("add", "--", *map(str, paths))
    git("commit", "-m", message, "--", *map(str, paths))
    draft = git("rev-parse", "HEAD")
    tree = git("rev-parse", "HEAD^{tree}")
    q.require(git("rev-parse", "HEAD^") == base, "Draft parent changed")
    for path in paths:
        q.require(git("rev-parse", draft + ":" + str(path)) == git("hash-object", "--no-filters", str(path)),
                  "Draft and verified working bytes differ")
    reply = exchange({"action": "publish", "draft": draft, "tree": tree, "expected": base,
                      "paths": list(map(str, paths)), "message": message})
    # Fetch the actual live branch independently of the publisher's receipt.
    git("fetch", "origin", "refs/heads/main")
    live = git("rev-parse", "FETCH_HEAD")
    q.require(live == reply["published"] and git("rev-parse", live + "^{tree}") == tree
              and git("rev-list", "--parents", "-n", "1", live).split()[1:] == [base],
              "Live tree or sole parent differs from draft")
    git("checkout", "--detach", live)
    q.require(queue.publication(queue.root, REPO) == live, "Publication superseded")
    return live


def push_ci(queue, head, exchange):
    # The trusted foreground operator relays the authenticated exact run returned by GitHub.
    run = exchange({"action": "verify-push-ci", "commit": head})["workflow_run"]
    q.require(run["head_sha"] == head and run["head_branch"] == "main" and run["event"] == "push"
              and run["repository"]["full_name"] == REPO and run["head_repository"]["full_name"] == REPO
              and run["path"] == ".github/workflows/validate.yml" and run["status"] == "completed"
              and run["conclusion"] == "success" and type(run["id"]) is int and run["id"] > 0,
              "Require authenticated successful push CI on exact published commit")
    q.require(queue.publication(queue.root, REPO) == head, "Live main changed")


def preserve(queue, path, person, row, parameters, reply):
    data = path.read_bytes()
    q.require(type(reply["bytes"]) is int and len(data) == reply["bytes"]
              and hashlib.sha256(data).hexdigest() == reply["sha256"], "Staged bytes differ from native return")
    started, returned = [q.parse_time(reply[k]) for k in ("submitted_at", "returned_at")]
    q.require(q.parse_time(row["authorized_at"]) <= started <= returned <= q.parse_time(queue.now()),
              "Origin timing outside current attempt")
    image = q.image_info(path)
    verify_decodable_original(data, image)
    suffix = {"image/png": ".png", "image/jpeg": ".jpg"}[image["mime_type"]]
    dest = BASE / "originals" / (person + suffix)
    receipt = BASE / "receipts" / (person + "-" + row["attempt"] + ".json")
    blob = hashlib.sha1(f"blob {len(data)}\0".encode() + data).hexdigest()
    q.require(blob not in q.git(queue.root, "ls-tree", "-r", "--format=%(objectname)", "HEAD").splitlines()
              and not any(queue.file(BASE / "originals").glob(person + ".*"))
              and not queue.file(receipt).exists(), "Duplicate original or receipt")
    with queue.file(dest).open("xb") as target:
        target.write(data)
    original = queue.pin(dest)
    q.require(original["sha256"] == hashlib.sha256(data).hexdigest() and q.image_info(queue.file(dest)) == image,
              "Saved original changed")
    row.update(state="saved", saved_at=queue.now(), original=original, image=image, owner_review="pending")
    q.atomic_json(queue.file(receipt), {"person_id": person, **row, "parameters": parameters,
                                        "origin_url": reply["origin_url"], "provider_usage": reply.get("provider_usage", "unavailable"),
                                        "submitted_at": reply["submitted_at"], "returned_at": reply["returned_at"]})
    row["receipt"] = queue.pin(receipt)
    return [dest, receipt]


def run(queue, expected, session, secret, capability_dir, exchange, correction=False, batch=None):
    """Start one finite invocation; saved pending reviews never block independent people."""
    q.require(batch is None or isinstance(batch, FirstPortraitBatch) and not correction,
              "A first-candidate batch cannot be a correction")
    source = None
    slots = batch.people if batch else ("simeon-v2",) if correction else PEOPLE
    admission_path = batch.admission if batch else CORRECTION if correction else ADMISSION
    for index, person in enumerate(slots):
        capability = capability_dir / (person + ".json")
        with queue.transition() as (ledger, people, base):
            rows = ledger["assignments"]
            q.require(expected == base and not set(slots[index:]).intersection(rows), "Changed head or spent slot")
            if batch:
                q.require(not set(slots[index:]).intersection(assigned_identities(rows))
                          and not set(slots[index:]).intersection(existing_original_ids(queue))
                          and all(target in people and people[target]["reason"] == "missing-first-candidate"
                                  for target in slots[index:]), "Batch target is not an unused first candidate")
                if source is None:
                    q.require(not any(row.get("admission", {}).get("path") == str(admission_path)
                                      for row in rows.values()), "Batch admission was already consumed")
            if source is None:
                source = admission(queue, session, secret, correction, batch)
            fresh(queue, source)
            entry = correction_entry(queue, rows) if correction else people[person]
            q.text_only_preflight(queue.root, entry["prompt"]["path"], capability)
            cap = q.strict_json(capability)
            # Report the live count before each charge. Account conservatively for earlier trial calls.
            baseline = source["provider_remaining_calls"]
            if type(baseline) is int:
                q.require(type(cap["provider_remaining_calls"]) is int
                          and cap["provider_remaining_calls"] <= baseline - index, "Stale remaining allowance")
            permit = dict(source, provider_remaining_calls=cap["provider_remaining_calls"])
            check_capacity(queue, permit, cap, rows)
            row = dict(id=secrets.token_hex(16), attempt=secrets.token_hex(16), dispatch=secrets.token_hex(16),
                       worker="foreground", session=session, state="dispatched", authorized_at=queue.now(),
                       assigned_from=base, execution_kind="independent-portrait-batch" if batch else
                       "simeon-v2-correction" if correction else "jacob-household-trial",
                       admission=queue.pin(admission_path),
                       prompt=entry["prompt"], profile=entry["profile"], profile_record_sha256=entry["profile_record_sha256"])
            if correction:
                row.update(person_id="simeon", profile_version=2, prior_attempt=rows["simeon"]["attempt"])
            rows[person] = row
            queue.save(ledger)
            charged = publish(queue, base, [LEDGER], "Charge one foreground attempt for " + person, exchange)
        push_ci(queue, charged, exchange)
        fresh(queue, source)
        q.require(queue.publication(queue.root, REPO) == charged, "Charge superseded")
        ready = exchange({"action": "check-live", "person_id": person, "charge_commit": charged,
                          "dispatch": row["dispatch"], "capability": str(capability)})
        q.require(ready["dispatch"] == row["dispatch"] and ready["holds"] == source["holds"]
                  and ready["service_limit_reached"] is False, "Service or scheduling holds changed")
        q.text_only_preflight(queue.root, entry["prompt"]["path"], capability)
        live_cap = q.strict_json(capability)
        q.require(live_cap == cap, "Capability or capacity changed after charge; reconcile")
        fresh(queue, source)
        q.require(queue.publication(queue.root, REPO) == charged, "Charge changed during live preflight")
        reply = exchange({"action": "generate-once", "person_id": person, "dispatch": row["dispatch"], "charge_commit": charged,
                          "parameters": cap["parameters"]})
        q.require(reply["dispatch"] == row["dispatch"] and reply["outcome"] == "original-returned"
                  and reply["origin_url"].startswith("https://"), "Missing or ambiguous originating return")
        staged = Path(reply["original"]).resolve(strict=True)
        q.require(staged.is_file() and staged.is_relative_to(Path(cap["scratch_directory"]).resolve()),
                  "Original outside private staging")
        with queue.transition() as (ledger, people, base):
            current = ledger["assignments"][person]
            q.require(base == charged and current == row, "Charged row changed; retain original for recovery")
            current["dispatch_head"] = charged
            paths = preserve(queue, staged, person, current, cap["parameters"], reply)
            queue.save(ledger)
            expected = publish(queue, base, [LEDGER, *paths], "Preserve exact foreground original for " + person, exchange)
        push_ci(queue, expected, exchange)
    return expected


def native_exchange(request):
    print(json.dumps(request), flush=True)
    line = sys.stdin.readline()
    q.require(line, "Input closed; reconcile current charge")
    return json.loads(line)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("expected_main")
    parser.add_argument("session")
    parser.add_argument("secret", type=Path)
    parser.add_argument("capability_dir", type=Path)
    parser.add_argument("--simeon-v2", action="store_true")
    args = parser.parse_args()
    queue = PortraitQueue(Path(__file__).resolve().parents[1])
    for options in ([], ["--push"]):
        q.require(q.git(queue.root, "remote", "get-url", *options, "origin") in
                  {"https://github.com/" + REPO + ".git", "git@github.com:" + REPO + ".git"},
                  "Require the canonical production origin")
    print(json.dumps({"completed": run(queue, args.expected_main, args.session, args.secret.read_bytes(),
                                       args.capability_dir, native_exchange, args.simeon_v2)}))
