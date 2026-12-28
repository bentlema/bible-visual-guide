"""One read-only replay across an entire active release. Never authorizes an effect."""
import argparse
import json
from pathlib import Path
import subprocess
import sys

import transaction_recovery as recovery
import review_group
from new_book_portraits import blob, encoded
from series_policy import digest
from series_protocol import SHA40, UUID4, match, parse
from transaction_recovery import check, producer

TICKETS = "requests/production-tickets/"
MANIFEST = "releases/batch-reader.json"
RUN_FIELDS = ("issuer_run", "issuer_commit", "verification_run", "verification_commit")


def tree_index(tree, expected):
    check(match(SHA40, expected) and tree["sha"] == expected and tree["truncated"] is False
          and isinstance(tree["tree"], list), "Refresh the complete private publisher tree")
    result = {}
    for entry in tree["tree"]:
        path = entry["path"]
        if path == MANIFEST or path.startswith(TICKETS):
            check(path not in result and entry["type"] == "blob" and entry["mode"] == "100644"
                  and match(SHA40, entry["sha"]), "Ambiguous publisher metadata")
            result[path] = entry["sha"]
    return result


def evidence_digest(result):
    return digest(json.dumps(result, sort_keys=True, separators=(",", ":"),
                             ensure_ascii=False, allow_nan=False).encode())


def restore(packet, data, requests, index, *, grouped=False):
    """Resolve only exact blob matches. Missing or ambiguous evidence is never synthesized."""
    check(len(requests) == len(data["issued"]) == len(data["verified"]) <= 18
          and set(requests) == set(range(len(requests))), "Reconcile missing requests or results")
    restored = dict(data, issued=[], verified=[])
    receipts = {}
    private = {}
    if grouped:
        for group in review_group.blocks(len(requests) - 8):
            items = [requests[8+i] for i in range(group.start, group.stop)]
            name = TICKETS + items[0]["request_id"] + ".json"
            oid = blob(review_group.canonical(review_group.envelope(items)))
            for i, item in enumerate(items):
                check(not i or TICKETS + item["request_id"] + ".json" not in index,
                      "Unexpected separate ticket in group")
                private[8+group.start+i] = (name, oid)
    for slot, (record, result) in enumerate(zip(data["issued"], data["verified"])):
        request = requests[slot]
        uid = request["request_id"]
        name, oid = private.get(slot, (TICKETS + uid + ".json", blob(encoded(request))))
        check(match(UUID4, uid) and (record == uid or record == request)
              and index.get(name) == oid,
              "Private request missing or changed. Use full transaction recovery")
        restored["issued"].append(request)
        if isinstance(result, dict) and set(result) == {"receipt_blob", "verification_sha256"}:
            path = (Path(packet.BASE) / "receipts" / (packet.PEOPLE[slot] + ".json")
                    if slot < 8 else Path(packet.KEYS) / "receipt.json")
            if path not in receipts:
                raw = path.read_bytes()
                receipts[path] = blob(raw), parse(raw)
            oid, doc = receipts[path]
            check(oid == result["receipt_blob"], "Changed receipt. Reconcile the complete output")
            saved = (doc if slot < 8 else doc["assets"][slot - 8])["verification"]
            check(result["verification_sha256"] == evidence_digest(saved),
                  "Verifier output differs from receipt")
            result = saved
        restored["verified"].append(result)
    return restored


def report(data, publisher, tree_sha):
    head = recovery.current_head()
    active = Path(producer.ACTIVE).read_bytes()
    release = digest(active)
    index = tree_index(data["tree"], tree_sha)
    check(index.get(MANIFEST) == blob(active), "Reconcile mismatched release bytes")
    scopes = [item["scope"] for item in parse(active)["packets"]]
    snapshots = data["snapshots"]
    check(set(data) == {"tree", "snapshots"} and isinstance(snapshots, list)
          and 1 <= len(scopes) <= 3 and len(set(scopes)) == len(scopes)
          and [s["scope"] for s in snapshots] == scopes, "Require all active scopes in release order")
    for scope, snapshot in zip(scopes, snapshots):
        recovery.validate_snapshot(snapshot, scope, head, publisher, release)
    packets = [producer.load(scope)[0] for scope in scopes]
    all_requests = recovery.guide_requests_many(packets)
    results, seen = [], set()
    for packet, snapshot in zip(packets, snapshots):
        requests = all_requests[packet.SCOPE]
        grouped = len(requests) > 8 and review_group.enabled(packet)
        full = restore(packet, snapshot, requests, index, grouped=grouped)
        row = recovery.packet_report(packet, head, publisher, full, requests)
        row["verified"] = []
        for uid in full["read_ids"]:
            check(uid not in seen, "Repeated batch read")
            seen.add(uid)
        if grouped:
            row["groups"] = [g.stop - g.start for g in review_group.check_runs(full["verified"][8:])]
        for slot, evidence in enumerate(full["verified"]):
            repeat = grouped and slot >= 8 and (slot - 8) % 4 != 0
            fields = ("request_id", "sha256") if repeat else (*RUN_FIELDS, "request_id", "sha256")
            for key in fields:
                value = evidence[key]
                check(value not in seen, "Duplicate evidence across the release")
                seen.add(value)
            row["verified"].append({key: evidence[key] for key in RUN_FIELDS})
        results.append(row)
    check(recovery.current_head() == head, "Guide changed during preflight")
    return dict(schema=1, guide_head=head, publisher_head=publisher, manifest_sha256=release,
                scopes=results, advisory_only=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--publisher-head", required=True)
    parser.add_argument("--tree-sha", required=True)
    args = parser.parse_args()
    try:
        limit = 4 * recovery.LIMIT
        raw = sys.stdin.buffer.read(limit + 1)
        check(len(raw) <= limit, "Oversized survey. Use full transaction recovery")
        result = report(parse(raw), args.publisher_head, args.tree_sha)
    except (ValueError, TypeError, KeyError, IndexError, AttributeError, OSError,
            subprocess.SubprocessError, RecursionError) as error:
        reason = str(error) if isinstance(error, recovery.Hold) else "Incomplete release evidence"
        print(json.dumps(dict(action="hold", reason=reason, advisory_only=True)))
        return 2
    print(json.dumps(result))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
