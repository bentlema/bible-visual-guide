"""One bounded foreground Bilhah attempt. No provider or scheduling client."""
import argparse
import hashlib
import json
from pathlib import Path
import re
import secrets
import subprocess
import tempfile
import time
from zoneinfo import ZoneInfo

from portrait_queue import BASE, LEDGER, PortraitQueue, q, verify_decodable_original

ADMISSION = BASE / "incidents/bilhah-foreground-admission.json"
DECISION = BASE / "reviews/bilhah-foreground-import.json"
RECEIPT = BASE / "recoveries/bilhah-foreground.json"
SCRIPT = "scripts/bilhah_foreground.py"
PROMPT = "b41d838ea52b1be72bb6d6fd0e4e315002739df3fc9bd612e12ecf279eb62a47"
PROFILE = "27ad72c65a377a7aab281efa16e0945aac23209f3ca6f4518de7f278693481da"
C_TASK = "6b1d4bd6df0c8190b49301d761c5b024"


def sha(data):
    return hashlib.sha256(data).hexdigest()


def publish(queue, base, paths, message):
    """Caller holds the checkout lock. Sibling commits cannot both fast-forward main."""
    git = lambda *args: q.git(queue.root, *args)
    git("add", "--", *map(str, paths))
    git("commit", "-m", message, "--", *map(str, paths))
    commit = git("rev-parse", "HEAD")
    q.require(git("rev-parse", "HEAD^") == base, "Publication parent changed")
    for path in paths:
        q.require(git("rev-parse", commit + ":" + str(path)) == git("hash-object", "--no-filters", str(path)),
                  "Git object differs from verified working bytes")
    git("push", "origin", commit + ":refs/heads/main")
    q.require(queue.publication(queue.root, "bentlema/bible-visual-guide") == commit,
              "Publication readback failed; reconcile")


    return commit


def verified_ci(queue, commit, permit):
    while True:
        fresh(queue, permit)
        command = ["gh", "run", "list", "--repo", "bentlema/bible-visual-guide", "--workflow", "validate.yml",
                   "--branch", "main", "--event", "push", "--commit", commit, "--json", "headSha,status,conclusion"]
        runs = json.loads(subprocess.check_output(command, timeout=30))
        if runs and all(r["status"] == "completed" for r in runs):
            q.require(all(r["headSha"] == commit and r["conclusion"] == "success" for r in runs),
                      "Claim CI failed; reconcile the charged attempt")
            return
        time.sleep(5)


def evidence(queue, path):
    envelope = q.strict_json(queue.file(path))
    records = {}
    for field in ("source_record", "review_record"):
        pin = envelope[field]
        q.require(pin["path"].startswith(str(BASE) + "/") and queue.pin(pin["path"]) == pin,
                  "Evidence source or independent review changed")
        q.git(queue.root, "cat-file", "-e", "HEAD:" + pin["path"])
        records[field] = q.strict_json(queue.file(pin["path"]))
    source, review = records["source_record"], records["review_record"]
    purpose = "native-foreground-admission" if path == ADMISSION else "foreground-original-import"
    q.require(source["kind"] == review["scope"] == purpose
              and source["author"] == "bentlema" and source["source_url"].startswith("https://")
              and review["decision"] == "verified" and review["source"] == envelope["source_record"]
              and review["reviewer"].strip() and review["reviewer"] not in (source["author"], source["session"])
              and review["review_url"].startswith("https://"), "Missing attributed exact-source review")
    return source


def fresh(queue, permit):
    now = q.parse_time(queue.now())
    observed, expires = (q.parse_time(permit[k]) for k in ("observed_at", "expires_at"))
    q.require(observed <= now < expires and (expires - observed).total_seconds() <= 900,
              "Require current, short-lived native allowance and standby observation")


def check_capacity(queue, permit, cap, rows):
    q.require(cap.get("service_limit_reached") is False, "Native service restriction or uncertain status")
    q.require(permit.get("service_limit_reached", False) is False, "Reviewed native restriction or uncertain status")
    key = "provider_remaining_calls"
    accounted = "native_limit" in permit or "reconciled_usage" in permit
    if accounted:
        limit, used = permit.get("native_limit"), permit.get("reconciled_usage")
        q.require(type(limit) is int and type(used) is int and 0 <= used <= limit,
                  "Invalid accounted native allowance")
        remaining = limit - used
        if key in permit:
            q.require(type(permit[key]) is int and permit[key] == remaining, "Conflicting native counts")
    else:
        q.require(key in permit, "Explicit reviewed capacity observation required")
        remaining = permit[key]
    q.require(key in cap and type(cap[key]) is type(remaining) and cap[key] == remaining,
              "Live and reviewed remaining allowance disagree")
    if "native_limit" in cap or "reconciled_usage" in cap:
        limit, used = cap.get("native_limit"), cap.get("reconciled_usage")
        q.require(type(limit) is int and type(used) is int and 0 <= used <= limit
                  and type(remaining) is int and limit - used == remaining,
                  "Reported native counts require reconciliation")
    if remaining != "unknown":
        q.require(type(remaining) is int and remaining >= 2, "Need headroom including Tubalcain")
    # The shared check takes None for unavailable headroom and checks reported daily limits independently.
    for field in ("provider_daily_limit", "provider_other_calls_today"):
        if field in permit:
            q.require(field in cap and type(cap[field]) is type(permit[field]) and cap[field] == permit[field],
                      "Reviewed daily evidence changed")
    queue.check_limit({**cap, key: None if remaining == "unknown" else remaining}, rows, "authorize", {})
    if cap.get("provider_daily_limit") is not None:
        # The daily check already charged today's rows. Reserve outstanding older work too.
        zone = ZoneInfo("America/Boise")
        today = q.parse_time(queue.now()).astimezone(zone).date()
        prior_outstanding = sum(
            row["state"] in {"reserved", "dispatched"} and not any(
                q.parse_time(row[k]).astimezone(zone).date() == today
                for k in ("reserved_at", "authorized_at") if k in row)
            for row in rows.values())
        daily = {**cap, key: None, "provider_other_calls_today": cap["provider_other_calls_today"] + prior_outstanding}
        queue.check_limit(daily, rows, "authorize", {})



def claim(queue, session, secret, capability, expected, check_ci=verified_ci):
    with queue.transition() as (ledger, people, base):
        rows = ledger["assignments"]
        q.require(base == expected and "bilhah" not in rows, "Stale head or Bilhah already assigned")
        entry = people["bilhah"]
        permit = evidence(queue, ADMISSION)
        q.require(entry["prompt"]["sha256"] == PROMPT and entry["profile_record_sha256"] == PROFILE
                  and permit["decision"] == "one-bilhah-first-attempt"
                  and permit["adapter"] == queue.pin(SCRIPT) and permit["ledger"] == queue.pin(LEDGER)
                  and permit["session"] == session and session.strip() and len(secret) == 32
                  and permit["claimant_sha256"] == sha(secret)
                  and permit["standby_task"] == C_TASK and permit["standby_status"] == "paused",
                  "Wrong admission, claimant or inputs")
        fresh(queue, permit)
        cap = q.strict_json(capability)
        q.text_only_preflight(queue.root, entry["prompt"]["path"], capability)
        check_capacity(queue, permit, cap, rows)
        row = dict(id=secrets.token_hex(16), attempt=secrets.token_hex(16), worker="foreground",
                   session=session, state="dispatched", authorized_at=queue.now(), assigned_from=base,
                   execution_kind="owner-supervised-foreground", admission=queue.pin(ADMISSION),
                   prompt=entry["prompt"], profile=entry["profile"], profile_record_sha256=PROFILE)
        rows["bilhah"] = row
        queue.save(ledger)
        commit = publish(queue, base, [LEDGER], "Charge the single foreground Bilhah attempt")
        check_ci(queue, commit, permit)
        q.require(queue.publication(queue.root, "bentlema/bible-visual-guide") == commit, "Admission superseded")
        fresh(queue, permit)
        return {**row, "published_head": commit}  # Only this successful invocation may relay the one go-ahead.


def import_original(queue, expected):
    with queue.transition() as (ledger, people, base):
        row = ledger["assignments"].get("bilhah", {})
        d = evidence(queue, DECISION)
        q.require(base == expected and row.get("state") == "dispatched"
                  and row.get("execution_kind") == "owner-supervised-foreground"
                  and row["admission"] == queue.pin(ADMISSION)
                  and d["attempt"] == row["attempt"] and d["assignment"] == row["id"]
                  and d["session"] == row["session"] and d["person_id"] == "bilhah"
                  and d["owner_decision"] == "accept-exact-original"
                  and d["independent_decision"] == "visual-and-provenance-verified"
                  and d["reported_prompt"] == row["prompt"] == people["bilhah"]["prompt"]
                  and d["profile"] == row["profile"] == people["bilhah"]["profile"],
                  "Import does not match the charged attempt and reviewed decision")
        q.require(d["outcome"] == "original-returned" and d["origin_url"].startswith("https://"),
                  "Require originating foreground trace")
        q.require(q.parse_time(row["authorized_at"]) <= q.parse_time(d["returned_at"]) <= q.parse_time(queue.now()),
                  "Original timestamp outside this attempt")
        source = d["source_commit"]
        q.require(re.fullmatch("[0-9a-f]{40}", source) and d["extension"] in ("png", "jpg"),
                  "Require pinned staging commit and native format")
        q.require(q.git(queue.root, "cat-file", "-t", source) == "commit", "Require source commit")
        dest = BASE / "originals" / ("bilhah." + d["extension"])
        data = subprocess.check_output(["git", "-C", str(queue.root), "cat-file", "blob", source + ":" + str(dest)])
        q.require(len(data) == d["bytes"] and sha(data) == d["sha256"], "Reviewed bytes differ")
        blob = q.git(queue.root, "rev-parse", source + ":" + str(dest))
        q.require(blob not in q.git(queue.root, "ls-tree", "-r", "--format=%(objectname)", "HEAD").splitlines()
                  and not any(queue.file(BASE / "originals").glob("bilhah.*"))
                  and not queue.file(RECEIPT).exists(), "Duplicate original or foreground receipt")
        with tempfile.NamedTemporaryFile() as tmp:
            tmp.write(data)
            tmp.flush()
            image = q.image_info(Path(tmp.name))
        verify_decodable_original(data, image)
        q.require(image["mime_type"] == {"png": "image/png", "jpg": "image/jpeg"}[d["extension"]],
                  "Native format disagrees with extension")
        target = queue.file(dest)
        target.parent.mkdir(parents=True, exist_ok=True)
        with target.open("xb") as stream:
            stream.write(data)
        original = queue.pin(dest)
        q.require(original["sha256"] == d["sha256"], "Saved bytes changed")
        receipt = dict(kind="owner-supplied-foreground-original", person_id="bilhah", claim=row.copy(),
                       review=queue.pin(DECISION), source_commit=source, original=original, image=image)
        q.atomic_json(queue.file(RECEIPT), receipt)
        row.update(state="saved", saved_at=queue.now(), original=original, image=image,
                   receipt=queue.pin(RECEIPT), owner_review="accepted-exact-original")
        queue.save(ledger)
        from portrait_key import render, verified_member
        member = verified_member(queue, "bilhah", people, ledger["assignments"])
        key = BASE / "keys/bilhah-foreground/key-001.png"
        key_receipt = key.with_name("receipt.json")
        queue.file(key).parent.mkdir(parents=True, exist_ok=False)
        render(queue.root, [member], queue.file(key))
        q.atomic_json(queue.file(key_receipt), {"members": [member], "comparison": queue.pin(key)})
        publish(queue, base, [dest, RECEIPT, LEDGER, key, key_receipt], "Preserve reviewed foreground Bilhah original and charge")
        return receipt


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    c = sub.add_parser("claim")
    c.add_argument("session")
    c.add_argument("secret", type=Path)
    c.add_argument("capability", type=Path)
    for p in (c, sub.add_parser("import")):
        p.add_argument("expected_head")
    args = parser.parse_args()
    queue = PortraitQueue(Path(__file__).resolve().parents[1])
    allowed = {"https://github.com/bentlema/bible-visual-guide.git",
               "git@github.com:bentlema/bible-visual-guide.git"}
    for options in ([], ["--push"]):
        q.require(q.git(queue.root, "remote", "get-url", *options, "origin") in allowed,
                  "Require the canonical production origin")
    result = (claim(queue, args.session, args.secret.read_bytes(), args.capability, args.expected_head)
              if args.command == "claim" else import_original(queue, args.expected_head))
    print(json.dumps(result))
