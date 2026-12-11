#!/usr/bin/env python3
"""Issue 18 portrait-only ledger. Every transition starts from clean published main."""
import argparse
from contextlib import contextmanager
import fcntl
import hashlib
import io
import json
import os
from pathlib import Path
import re
import sys
import uuid
from zoneinfo import ZoneInfo

from PIL import Image, ImageFile, features

# Import the repository module explicitly; the standard library also has a module called queue.
import importlib.util

spec = importlib.util.spec_from_file_location("visual_bible_queue", Path(__file__).with_name("queue.py"))
q = importlib.util.module_from_spec(spec)
spec.loader.exec_module(q)

REPO = "bentlema/bible-visual-guide"
BASE = Path("production/portraits")
MANIFEST = BASE / "manifest.json"
LEDGER = BASE / "ledger.json"
REVIEW = BASE / "manifest-review.json"
WORKERS = {"000004": "6b19dccb73c08190a5c4f655a10a4de5", "000005": "6b19dd04b8408190a57e7d6e2403287e"}
SLUG = re.compile(r"[a-z0-9][a-z0-9-]{0,119}")
UUID = re.compile(r"[0-9a-f]{8}(?:-[0-9a-f]{4}){3}-[0-9a-f]{12}")


def verify_decodable_original(data, framed):
    """Decode the exact immutable bytes to be saved, including every frame."""
    q.require(not ImageFile.LOAD_TRUNCATED_IMAGES, "Strict image decoding is required")
    expected_format = {"image/jpeg": "JPEG", "image/png": "PNG"}[framed["mime_type"]]
    try:
        with Image.open(io.BytesIO(data), formats=[expected_format]) as image:
            q.require(image.format == expected_format and image.size == (framed["width"], framed["height"]),
                      "Decoded type or dimensions differ from the staged original")
            for frame in range(getattr(image, "n_frames", 1)):
                image.seek(frame)
                image.load()
    except (OSError, ValueError, SyntaxError, EOFError, Image.DecompressionBombError) as exc:
        raise q.QueueError("Undecodable portrait original; preserve external bytes and reconcile this dispatch") from exc


class PortraitQueue:
    def __init__(self, root, publication=q.verify_publication, now=q.timestamp):
        self.root = Path(root).resolve()
        self.publication = publication
        self.now = now

    def file(self, relative):
        path = self.root / relative
        q.require(path.resolve() == path and path.is_relative_to(self.root), "Unexpected path or symlink")
        return path

    def pin(self, relative):
        return q.fingerprint(self.root, self.file(relative))

    def manifest(self):
        data = q.strict_json(self.file(MANIFEST))
        q.require(data["schema_version"] == 1 and data["kind"] == "issue-18-reference-portraits",
                  "Expected the finite issue 18 reference manifest")
        q.require(isinstance(data["source_registry"], list) and data["source_registry"], "Source registry is required")
        for pin in data["source_registry"]:
            q.require(self.pin(pin["path"]) == pin, "Source registry changed")
        people = {}
        prompts = set()
        for row in data["entries"]:
            person = row["person_id"]
            q.require(SLUG.fullmatch(person) and person not in people, "Invalid or duplicate identity")
            q.require(row["book"] in {"Genesis", "Exodus"} and row["name"].strip() and row["reference"].strip(),
                      "Require the identity's book, name and reference")
            reason = row["reason"]
            q.require(reason == "missing-first-candidate" or
                      (reason == "requested-revision" and row["name"] in {"Seth", "Enos"}), "Outside issue 18")
            for key in ("profile", "prompt"):
                pin = row[key]
                q.require(pin["path"].startswith(("art-direction/", "production/portraits/")) and
                          self.pin(pin["path"]) == pin, "Changed or invalid portrait inputs")
            path = row["prompt"]["path"]
            q.require(path.endswith(".txt") and self.file(path).read_bytes().decode("utf-8").endswith(".")
                      and row["prompt"]["sha256"] not in prompts, "Require unique exact portrait prompt bytes")
            prompts.add(row["prompt"]["sha256"])
            people[person] = row
        q.require(type(data["total"]) is int and len(people) == data["total"], "Allowlist count mismatch")
        return people

    @contextmanager
    def transition(self, initializing=False):
        with self.file(".production.lock").open("a") as lock:
            fcntl.flock(lock, fcntl.LOCK_EX)
            head = self.publication(self.root, REPO)
            people = self.manifest()
            manifest_pin = self.pin(MANIFEST)
            review = q.strict_json(self.file(REVIEW))
            q.require(review["decision"] == "ready" and review["reviewer"] == "000006"
                      and UUID.fullmatch(review["scheduler_run"]) and review["manifest"] == manifest_pin
                      and review["adapter"] == self.pin("scripts/portrait_queue.py")
                      and review["queue_helpers"] == self.pin("scripts/queue.py"), "Need independent exact-input review")
            if initializing:
                q.require(not self.file(LEDGER).exists(), "The ledger is already prepared")
                state = {"schema_version": 1, "manifest": manifest_pin, "review": self.pin(REVIEW), "assignments": {}}
            else:
                state = q.strict_json(self.file(LEDGER))
                q.require(state["schema_version"] == 1 and state["manifest"] == manifest_pin and
                          state["review"] == self.pin(REVIEW), "Allowlist or review changed after preparation")
            q.require(not q.strict_json(self.file("production/queue.json"))["control"]["enabled"],
                      "Narrative release must remain held")
            yield state, people, head

    def check_limit(self, evidence, rows, action, row):
        remaining = evidence.get("provider_remaining_calls")
        if remaining is not None:
            q.require(type(remaining) is int and remaining >= 0, "Invalid reported remaining service allowance")
            outstanding = sum(other["state"] in {"reserved", "dispatched"}
                              for other in rows.values() if other is not row)
            q.require(remaining > outstanding, "Insufficient service capacity for outstanding reservations")
        limit = evidence.get("provider_daily_limit")
        if limit is None:
            return
        q.require(type(limit) is int and limit >= 0, "Invalid reported service limit")
        zone = ZoneInfo("America/Boise")
        today = q.parse_time(self.now()).astimezone(zone).date()
        def charged_today(item):
            return any(q.parse_time(item[key]).astimezone(zone).date() == today
                       for key in ("reserved_at", "authorized_at") if key in item)
        charged = sum(charged_today(item) for item in rows.values())
        needs_new = action in {"begin", "authorize", "verify-dispatch"} and not charged_today(row)
        other_usage = evidence.get("provider_other_calls_today")
        q.require(type(other_usage) is int and other_usage >= 0,
                  "Absolute service ceiling needs verified outside usage, or report actual remaining capacity")
        q.require(charged + other_usage + int(needs_new) <= limit, "Reported daily service limit reached")

    def save(self, state):
        q.atomic_json(self.file(LEDGER), state)

    def prepare(self):
        with self.transition(initializing=True) as (state, people, head):
            self.save(state)
            return {"total": len(people), "source_head": head}

    def assign(self, person, worker):
        with self.transition() as (state, people, head):
            rows = state["assignments"]
            q.require(worker in WORKERS and person in people and person not in rows, "Ineligible assignment")
            q.require(all(row["worker"] != worker or row["state"] == "saved" for row in rows.values()),
                      "Worker has outstanding work")
            row = {"id": uuid.uuid4().hex, "worker": worker, "state": "assigned", "assigned_from": head}
            rows[person] = row
            self.save(state)
            return row

    def operate(self, action, person, worker, assignment, run, capability, dispatch=None, original=None):
        with self.transition() as (state, people, head):
            rows = state["assignments"]
            row = rows.get(person)
            q.require(worker in WORKERS and row and row["worker"] == worker and row["id"] == assignment,
                      "Published assignment does not match")
            q.require(UUID.fullmatch(run), "Expected fresh scheduler occurrence UUID")
            evidence = q.strict_json(Path(capability))
            q.require(evidence["task_id"] == WORKERS[worker] and evidence["scheduler_run"] == run,
                      "Capability belongs to another task or occurrence")
            prompt = people[person]["prompt"]["path"]
            q.require(features.check_codec("jpg") and features.check_codec("zlib")
                      and not ImageFile.LOAD_TRUNCATED_IMAGES, "Strict JPEG and PNG decoders must be available")
            q.text_only_preflight(self.root, prompt, capability)
            scratch = Path(evidence["scratch_directory"]).resolve()
            if action != "record":
                self.check_limit(evidence, rows, action, row)
                q.require(evidence.get("service_limit_reached") is False, "Check actual service availability first")
            if action == "claim":
                q.require(row["state"] == "assigned" and all(r.get("run") != run for r in rows.values()),
                          "Claim or occurrence already used")
                row.update(state="claimed", run=run, claimed_from=head)
            else:
                q.require(row.get("run") == run, "Another scheduler occurrence owns this work")
            if action == "begin":
                q.require(row["state"] == "claimed", "No unused claim")
                row.update(state="reserved", reserved_at=self.now(), reserved_from=head,
                           attempt=uuid.uuid4().hex, prompt=people[person]["prompt"], profile=people[person]["profile"])
            if action == "authorize":
                q.require(row["state"] == "reserved", "No undispatched reservation")
                nonce = os.urandom(32)
                with (scratch / (assignment + ".once")).open("xb") as stream:
                    stream.write(nonce)
                row.update(state="dispatched", dispatch=uuid.uuid4().hex, authorized_at=self.now(), reserved_head=head,
                           proof=hashlib.sha256(nonce).hexdigest())
            if action in {"verify-dispatch", "record"}:
                q.require(row["state"] == "dispatched" and dispatch and row["dispatch"] == dispatch,
                          "No matching live dispatch")
            if action == "verify-dispatch":
                zone = ZoneInfo("America/Boise")
                q.require(q.parse_time(self.now()).astimezone(zone).date() ==
                          q.parse_time(row["authorized_at"]).astimezone(zone).date(), "Dispatch date changed")
                token = scratch / (assignment + ".once")
                q.require(token.is_file() and hashlib.sha256(token.read_bytes()).hexdigest() == row["proof"],
                          "Missing uninterrupted invocation proof, or dispatch already consumed")
                os.link(token, scratch / (assignment + ".used"))
                token.unlink()
                return {"publication_verified": True, "published_commit": head, "dispatch_id": dispatch, "prompt": row["prompt"]}
            if action == "record":
                used = scratch / (assignment + ".used")
                q.require(used.is_file() and hashlib.sha256(used.read_bytes()).hexdigest() == row["proof"],
                          "No consumed dispatch proof for this original")
                q.require(original is not None, "Provide the exact externally staged original")
                source = Path(original).resolve(strict=True)
                q.require(source.is_file() and source.is_relative_to(scratch), "Original must be in external staging")
                data = source.read_bytes()
                info = q.image_info(source)
                verify_decodable_original(data, info)
                extension = ".png" if info["mime_type"] == "image/png" else ".jpg"
                output = self.file(BASE / "originals" / (person + extension))
                receipt = self.file(BASE / "receipts" / (person + "-" + run + ".json"))
                q.require(not output.exists() and not receipt.exists(), "Preserve existing original and receipt")
                # The Git object name, decoder and destination must all identify the same byte string.
                header = f"blob {len(data)}\0".encode("ascii")
                blob = hashlib.sha1(header + data).hexdigest()
                published_blobs = q.git(self.root, "ls-tree", "-r", "--format=%(objectname)", "HEAD").splitlines()
                q.require(blob not in published_blobs, "A previously published file cannot be a new original")
                digest = hashlib.sha256(data).hexdigest()
                q.require(all(r.get("original", {}).get("sha256") != digest for r in rows.values()),
                          "Duplicate generated original")
                output.parent.mkdir(parents=True, exist_ok=True)
                with output.open("xb") as target:
                    target.write(data)
                saved = self.pin(output.relative_to(self.root))
                q.require(saved["sha256"] == digest and q.image_info(output) == info, "Original preservation failed")
                row.update(state="saved", original=saved, image=info, dispatch_head=head,
                           saved_at=self.now(), owner_review="pending")
                q.atomic_json(receipt, {"person_id": person, **row, "parameters": evidence["parameters"],
                                        "provider_usage": evidence.get("provider_usage", "unavailable")})
                row["receipt"] = self.pin(receipt.relative_to(self.root))
            self.save(state)
            return row


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="action", required=True)
    sub.add_parser("validate-manifest")
    sub.add_parser("prepare")
    for action in ("assign", "claim", "begin", "authorize", "verify-dispatch", "record"):
        p = sub.add_parser(action)
        p.add_argument("--person", required=True)
        p.add_argument("--worker", choices=WORKERS, required=True)
        if action == "assign":
            continue
        for arg in ("assignment", "run", "capability"):
            p.add_argument("--" + arg, required=True)
        if action in {"verify-dispatch", "record"}:
            p.add_argument("--dispatch", required=True)
        if action == "record":
            p.add_argument("--original", required=True)
    args = vars(parser.parse_args())
    action = args.pop("action")
    ledger = PortraitQueue(Path(__file__).resolve().parents[1])
    try:
        if action == "validate-manifest":
            result = {"total": len(ledger.manifest()), "manifest": ledger.pin(MANIFEST)}
        elif action == "prepare":
            result = ledger.prepare()
        elif action == "assign":
            result = ledger.assign(**args)
        else:
            result = ledger.operate(action, **args)
        print(json.dumps(result))
    except (q.QueueError, OSError, TypeError, KeyError, ValueError) as exc:
        print(str(exc), file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
