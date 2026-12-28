"""Prepare one pinned group and replay independent public evidence. No network or uploads."""
import argparse
import json
import os
from pathlib import Path
import secrets
import uuid

import new_book_portraits as transactions
import series_producer as producer
import series_protocol as protocol
import series_sheet
import portrait_four
import sheet_checkpoint
import verify_review_group as verifier
from series_policy import digest
from series_protocol import parse, require, target
from verify_series_asset import CONTEXT, validate

BOUNDARIES = (0, 4, 8, 10)
RUN_FIELDS = ("issuer_run", "issuer_commit", "verification_run", "verification_commit")


def enabled(packet):
    pins = parse(Path(packet.RELEASE).read_bytes())["pins"]
    overlap = verifier.PINS.intersection(pins)
    require(not overlap or overlap == verifier.PINS, "Partial group release")
    return bool(overlap)


def blocks(count):
    require(count in BOUNDARIES, "Stop at a verified group boundary")
    return [slice(start, end) for start, end in zip(BOUNDARIES, BOUNDARIES[1:]) if end <= count]


def envelope(items):
    return dict(schema=1, purpose="issue-review-group", requests=items)


def canonical(value):
    return (json.dumps(value, indent=2, sort_keys=True) + "\n").encode()


def check_runs(rows):
    """Runs are reusable only within one exact group independently replayed below."""
    groups = blocks(len(rows))
    for field in RUN_FIELDS:
        require(len({r[field] for r in rows}) == len(groups)
                and all(len({r[field] for r in rows[group]}) == 1 for group in groups),
                "Missing, repeated or split group run")
    for field in ("version_id", "request_id", "ticket_sha256", "sha256", "verification_request_sha256"):
        require(len({r[field] for r in rows}) == len(rows), "Duplicate member evidence")
    return groups


def verified(record, sha, evidence):
    producer.check_evidence(evidence)
    req = record["request"]
    key, _ = target(req)
    path = Path(producer.REQUESTS) / (req["request_id"] + ".json")
    require(sha == digest(producer.pinned(path, evidence["verification_commit"])),
            "Verification record changed")
    require(evidence["verification_request_sha256"] == sha and evidence["key"] == key
            and evidence["content_type"] == req["content_type"] and evidence["bytes"] == req["size"]
            and all(evidence[k] == req[k] for k in ("sha256", "request_id", "source_commit", "source_sha256"))
            and all(evidence[k] == record[k] for k in ("version_id", "issuer_run", "issuer_commit", "ticket_sha256")),
            "Member differs from exact readback")
    return record, evidence


def replay(raw, issued, rows):
    """Never infer missing readbacks from a successful job or a different member."""
    by_id = {}
    for group in check_runs(rows):
        commit = rows[group.start]["verification_commit"]
        parent = producer.git("show", "-s", "--format=%P", commit)
        records = verifier.read_group(dict(CONTEXT, PUSH_BEFORE=parent, GITHUB_SHA=commit))
        for (record, sha), evidence in zip(records, rows[group], strict=True):
            by_id[evidence["request_id"]] = verified(record, sha, evidence)
    return sheet_checkpoint.next_slot(raw, issued, rows, lambda item: by_id[item["request_id"]])


def packet_plan(scope):
    packet, _ = producer.load(scope)
    require(enabled(packet) and portrait_four.state(packet)[:2] == (8, 8), "Unreleased or incomplete group")
    path = Path(packet.KEYS) / "asset-plan.json"
    require(not (path.parent / "receipt.json").exists(), "Finalized packet")
    head = producer.git("rev-parse", "HEAD")
    require(head == producer.git("rev-parse", "origin/main")
            and not producer.git("status", "--porcelain", "--untracked-files=all"), "Refresh clean main")
    raw = producer.pinned(path, head)
    plan = parse(raw)
    series_sheet.check_plan(packet, plan)
    sheet_checkpoint.expected(raw)
    source = verifier.history(head, str(path))[str(path)]
    return packet, plan, raw, source


def next_group(packet, raw, snapshot):
    import transaction_recovery as recovery
    head = recovery.current_head()
    recovery.validate_snapshot(snapshot, packet.SCOPE, head, snapshot["publisher_head"],
                               digest(Path(producer.ACTIVE).read_bytes()))
    requests = recovery.guide_requests(packet)
    report = recovery.packet_report(packet, head, snapshot["publisher_head"], snapshot, requests)
    start = report["verified_assets"]
    require(start in BOUNDARIES[:-1] and report["action"] == "restore_checkpoint"
            and report["next"] == packet.FILES[start] and digest(raw) ==
            digest((Path(packet.KEYS) / "asset-plan.json").read_bytes()), "Unresolved or spent group")
    return start, packet.FILES[start:start+4]


def prepare(scope, snapshot, output, destination):
    packet, plan, raw, source = packet_plan(scope)
    start, names = next_group(packet, raw, parse(sheet_checkpoint.private(snapshot).read_bytes()))
    requests = []
    for name, item in zip(names, plan["assets"][start:start+4], strict=True):
        data = sheet_checkpoint.private(Path(output) / (name + (".jpg" if name == "comparison" else ".png")))
        sheet_checkpoint.validate(data.read_bytes(), item)
        r = dict(schema=1, purpose="production-asset-upload", request_id=str(uuid.uuid4()),
                 nonce=secrets.token_hex(32), sha256=item["sha256"], size=item["size"],
                 content_type=item["content_type"], asset=dict(kind="comparison", book=packet.book,
                 packet_id=scope, asset_id=name, creative_version=1), source_commit=source,
                 source_sha256=digest(raw))
        require(protocol.validate_provenance(r, raw) == item["key"], "Wrong planned key")
        requests.append(r)
    transactions.create(sheet_checkpoint.private(destination), canonical(envelope(requests)))
    print("One private group", requests[0]["request_id"], "at offset", start)


def verification_files(packet, plan, raw, source, doc, commit, run, receipts):
    items = doc["requests"]
    require(doc == envelope(items) and type(doc["schema"]) is int and len(items) in (2, 4),
            "Invalid envelope")
    slots = [packet.ordinal(r) - 8 for r in items]
    require(slots in ([0,1,2,3], [4,5,6,7], [8,9]), "Wrong group")
    results = {}
    seen = set()
    for slot, req in zip(slots, items, strict=True):
        item = plan["assets"][slot]
        name = packet.FILES[slot]
        one = parse((receipts / (name + ".json")).read_bytes())
        require(req["source_commit"] == source and protocol.validate_provenance(req, raw) == item["key"]
                and one["bucket"] == protocol.BUCKET and one["ticket_run"] == run
                and all(one[k] == item[k] for k in ("key", "sha256", "size"))
                and one["encryption"] == "AES256", "Upload receipt mismatch")
        for value in (req["request_id"], req["nonce"], one["version"], one["s3_request_id"], one["ticket_sha256"]):
            require(value not in seen, "Duplicate group evidence")
            seen.add(value)
        record = dict(schema=1, purpose="verify-production-asset", request=req,
                      version_id=one["version"], issuer_run=run, issuer_commit=commit,
                      ticket_sha256=one["ticket_sha256"], s3_request_id=one["s3_request_id"])
        path = Path(producer.REQUESTS) / (req["request_id"] + ".json")
        encoded = transactions.encoded(record)
        validate(str(path), encoded, CONTEXT)
        require(not path.exists(), "Verification already requested")
        results[path] = encoded
    return slots[0], results


def finalize(scope, results):
    packet, plan, raw, _ = packet_plan(scope)
    rows = parse(sheet_checkpoint.private(results).read_bytes())
    require(len(rows) == 10, "Incomplete derived evidence")
    import transaction_recovery as recovery
    requests = recovery.guide_requests(packet)
    require(set(requests) == set(range(18)) and
            replay(raw, [requests[i] for i in range(8,18)], rows) is None, "Incomplete group history")
    assets = [dict(item, bucket=protocol.BUCKET, version_id=v["version_id"], verification=v)
              for item, v in zip(plan["assets"], rows, strict=True)]
    receipt = dict(schema=1, scope=scope, source_commit=plan["source_commit"], asset_plan_sha256=digest(raw),
                   members=plan["members"], assets=assets, owner_review="pending")
    transactions.create(Path(packet.KEYS) / "receipt.json", transactions.encoded(receipt))


def main():
    os.umask(0o077)
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("scope")
    sub = p.add_subparsers(dest="mode", required=True)
    a = sub.add_parser("prepare")
    for field in ("snapshot", "output", "destination"):
        a.add_argument(field)
    b = sub.add_parser("verify-files")
    for field in ("envelope", "issuer_commit", "receipts"):
        b.add_argument(field)
    b.add_argument("issuer_run", type=int)
    sub.add_parser("finalize").add_argument("results")
    args = p.parse_args()
    protocol.book(args.scope)
    if args.mode == "prepare":
        prepare(args.scope, args.snapshot, args.output, args.destination)
    elif args.mode == "verify-files":
        start, files = verification_files(*packet_plan(args.scope),
            parse(sheet_checkpoint.private(args.envelope).read_bytes()), args.issuer_commit,
            args.issuer_run, sheet_checkpoint.private(args.receipts))
        for path, data in files.items():
            transactions.create(path, data)
        print("Verify review group", args.scope, start)
    else:
        finalize(args.scope, args.results)


if __name__ == "__main__":
    main()
