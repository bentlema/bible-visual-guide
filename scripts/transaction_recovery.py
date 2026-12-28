"""Read-only triage for one active S3 scope. No result authorizes a side effect."""
import argparse
import json
from pathlib import Path
import subprocess
import sys

import review_backlog
import review_group
import portrait_four
import series_producer as producer
import series_sheet
import sheet_checkpoint
from series_policy import digest
from series_protocol import SHA40, UUID4, book, match, parse

FIELDS = {"schema", "scope", "guide_head", "publisher_head", "manifest_sha256",
          "history_complete", "unresolved", "read_ids", "issued", "verified"}
LIMIT = 1024 * 1024


class Hold(ValueError):
    """Only literal, non-secret recovery advice is safe to display."""


def check(condition, reason):
    if not condition:
        raise Hold(reason)


def validate_snapshot(data, scope, guide, publisher, manifest_sha256):
    check(set(data) == FIELDS and type(data["schema"]) is int and data["schema"] == 1
          and data["scope"] == scope and match(SHA40, guide) and match(SHA40, publisher)
          and data["guide_head"] == guide and data["publisher_head"] == publisher
          and data["manifest_sha256"] == manifest_sha256, "Refresh both heads and release pins")
    check(data["history_complete"] is True and data["unresolved"] == [],
          "Reconcile missing history, staged work and uncertain transactions")
    check(all(isinstance(data[k], list) for k in ("issued", "verified", "read_ids")),
          "Incomplete evidence arrays")
    reads = data["read_ids"]
    check(len(reads) <= 1 and all(match(UUID4, r) for r in reads),
          "Ambiguous read history. Preserve the existing checkpoint and never request another read")


def guide_requests_many(packets):
    """An apparent prefix is unsafe if a request or plan was removed or omitted."""
    paths = [producer.REQUESTS]
    for packet in packets:
        paths.extend(str(Path(packet.KEYS) / name) for name in ("asset-plan.json", "receipt.json"))
    tracked = producer.git("ls-files", "--", *paths).splitlines()
    history = producer.git("log", "--full-history", "--no-renames", "--name-status",
                           "--format=", "HEAD", "--", *paths).splitlines()
    check(sorted(history) == sorted("A\t" + path for path in tracked),
          "Guide request, plan or packet receipt history is not append-only")
    selected = {packet.SCOPE: {} for packet in packets}
    for name in tracked:
        if not name.startswith(producer.REQUESTS):
            continue
        path = Path(name)
        request = parse(path.read_bytes())["request"]
        asset = request["asset"]
        for packet in packets:
            if packet.SCOPE in (asset.get("scope"), asset.get("packet_id")):
                slots = selected[packet.SCOPE]
                slot = packet.ordinal(request)
                check(path.stem == request["request_id"] and slot not in slots,
                      "Reconcile conflicting guide requests")
                slots[slot] = request
    return selected


def guide_requests(packet):
    return guide_requests_many([packet])[packet.SCOPE]


def reconcile(packet, progress, data, requests, plan, closed, *, grouped=False):
    charged, saved, sources, _ = progress
    issued, verified = data["issued"], data["verified"]
    count = len(issued)
    check(len(verified) == count, "Correlate tickets, private PUT receipts and verifier jobs. Do not reissue or PUT")
    check(requests == dict(enumerate(issued)), "Missing or conflicting issuer or guide verification history")
    check(0 <= saved <= charged <= 8 and saved <= count <= 18 and charged % 2 == 0
          and (saved == 8 or (count <= charged and not data["read_ids"] and plan is None))
          and (not closed or (count == 18 and plan is not None)),
          "Reconcile charges, receipts and sheet boundaries")
    runs = verified
    if grouped and count > 8:
        groups = review_group.check_runs(verified[8:])
        runs = verified[:8] + [verified[8 + group.start] for group in groups]
    check(all(len({row[k] for row in verified}) == count for k in ("request_id", "version_id", "sha256"))
          and all(len({row[k] for row in runs}) == len(runs) for k in review_group.RUN_FIELDS),
          "Repeated request, object, digest, commit or workflow evidence")
    check(all(packet.ordinal(req) == i for i, req in enumerate(issued)),
          "Reconcile request order and scope")
    base = Path(packet.BASE)
    for i, req in enumerate(issued[:8]):
        person = packet.PEOPLE[i]
        vr, evidence = producer.verified_request(verified[i])
        check(vr["request"] == req and req["source_commit"] == sources[person],
              "Reconcile the original ticket and pinned charge")
        if i < saved:
            receipt = parse((base / "receipts" / (person + ".json")).read_bytes())
            check(receipt["verification"] == evidence, "Saved original differs from remote evidence")
            if not plan:
                producer.verify_saved(base, person)
    if charged != saved:
        if count > saved:
            raise Hold("Reconcile the existing verified original and finish only its missing receipt in order")
        raise Hold("Preserve private PNGs and charge evidence. Never regenerate a charged identity")
    if saved < 8:
        return "check_pair_admission", list(packet.PEOPLE[saved:saved + 2])
    if plan is None:
        check(count == 8, "Missing published plan. Preserve the checkpoint")
        check(not data["read_ids"], "Read already requested. Locate the existing private build and plan")
        return "check_read_preflight", None
    check(len(data["read_ids"]) == 1, "Missing read history. Recover the existing checkpoint")
    series_sheet.check_plan(packet, parse(plan))
    next_id = (review_group.replay(plan, issued[8:], verified[8:]) if grouped else
               sheet_checkpoint.next_slot(plan, issued[8:], verified[8:], producer.verified_request))
    if closed:
        folder = Path(packet.KEYS)
        review_backlog.review(folder)
        receipt = parse((folder / "receipt.json").read_bytes())
        check([row["verification"] for row in receipt["assets"]] == verified[8:],
              "Final receipt differs from authenticated verifier results")
        return "complete", None
    if next_id is None:
        return "check_final_receipt", None
    return "restore_checkpoint", next_id


def current_head():
    head = producer.git("rev-parse", "HEAD")
    check(head == producer.git("rev-parse", "origin/main")
          and producer.git("rev-parse", "--is-shallow-repository") == "false"
          and not producer.git("status", "--porcelain", "--untracked-files=all"),
          "Refresh a clean full-history guide checkout")
    return head


def packet_report(packet, head, publisher, data, requests):
    progress = portrait_four.state(packet)
    folder = Path(packet.KEYS)
    path = folder / "asset-plan.json"
    action, subject = reconcile(packet, progress, data, requests,
                                path.read_bytes() if path.is_file() else None,
                                (folder / "receipt.json").is_file(), grouped=review_group.enabled(packet))
    if action == "check_pair_admission" and portrait_four.enabled(packet):
        offset = progress[1]
        action = "check_wave_admission"
        subject = list(packet.PEOPLE[offset:offset+(4 if offset in (0, 4) else 2)])
    check(current_head() == head, "Guide head changed. Reconcile again")
    return dict(scope=packet.SCOPE, guide_head=head, publisher_head=publisher,
                charged=progress[0], saved=progress[1], verified_assets=max(0, len(data["verified"]) - 8),
                action=action, next=subject, advisory_only=True)


def report(scope, publisher, data):
    book(scope)
    head = current_head()
    validate_snapshot(data, scope, head, publisher, digest(Path(producer.ACTIVE).read_bytes()))
    packet, _ = producer.load(scope)
    return packet_report(packet, head, publisher, data, guide_requests(packet))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("scope")
    parser.add_argument("--publisher-head", required=True)
    args = parser.parse_args()
    try:
        raw = sys.stdin.buffer.read(LIMIT + 1)
        check(len(raw) <= LIMIT, "Oversized evidence")
        result = report(args.scope, args.publisher_head, parse(raw))
    except (ValueError, TypeError, KeyError, IndexError, AttributeError, OSError,
            subprocess.SubprocessError, RecursionError) as error:
        reason = str(error) if isinstance(error, Hold) else "Invalid or missing evidence. Reconcile without replay"
        print(json.dumps(dict(action="hold", reason=reason, advisory_only=True)))
        return 2
    print(json.dumps(result))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
