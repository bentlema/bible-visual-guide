"""Read-only guide CI for a single current-release plan, receipt or full owner decision."""
from datetime import date
import json
import os
from pathlib import Path
import re

import media_guard
import review_backlog
import review_group
import series_producer as producer
import series_sheet
import sheet_checkpoint
import transaction_recovery
from series_policy import digest
from series_protocol import BUCKET, SHA40, SHA64, book, match, parse, require
from series_producer import git
from verify_series_asset import CONTEXT

SUBJECT = re.compile(r"S3 review - (plan|receipt|approve) ([0-9]{8}-[a-z0-9]+-[a-z0-9-]+)")
FILES = {"plan": "asset-plan.json", "receipt": "receipt.json", "approve": "owner-decisions.json"}


def same(actual, expected):
    # Python otherwise equates true, 1 and 1.0.
    return json.dumps(actual, sort_keys=True, allow_nan=False) == json.dumps(expected, sort_keys=True, allow_nan=False)


def event(env):
    before, head = env["PUSH_BEFORE"], env["GITHUB_SHA"]
    require(match(SHA40, before) and match(SHA40, head) and all(env.get(k) == v for k, v in CONTEXT.items())
            and git("rev-parse", "--is-shallow-repository") == "false" and git("rev-parse", "HEAD") == head
            and git("show", "-s", "--format=%P", head) == before
            and not git("status", "--porcelain", "--untracked-files=all"), "Require clean owner push and full history")
    hint = SUBJECT.fullmatch(git("show", "-s", "--format=%s", head))
    require(hint, "Unexpected metadata subject")
    kind, scope = hint.groups()
    book(scope)
    path = f"production/portraits/keys/{scope}/{FILES[kind]}"
    require(git("diff", "--no-renames", "--name-status", "-z", before, head, "--") == "A\0" + path + "\0"
            and git("ls-tree", head, "--", path).startswith("100644 blob ")
            and git("ls-tree", head, "--", media_guard.MARKER).startswith("100644 blob "),
            "Expected one regular metadata addition")
    raw = producer.pinned(Path(path), head)
    require(len(raw) <= 512 * 1024, "Oversized metadata")
    media_guard.check_proposal(json.dumps([dict(path=path, mode="100644", type="blob",
                                                content=raw.decode("utf-8"))]).encode())
    return kind, scope, before


def added(path):
    commit = git("log", "--full-history", "--format=%H", "HEAD", "--", str(path))
    require(match(SHA40, commit) and git("ls-tree", commit, "--", str(path)).startswith("100644 blob ")
            and git("diff-tree", "-r", "--no-renames", "--no-commit-id", "--name-status", commit,
                    "--", str(path)) == "A\t" + str(path), "Replaced or missing metadata")
    return commit


def prior_decisions(packet, plan):
    # Preserve all earlier decisions, including old grouped records. Treat any
    # collision as a stop, irrespective of how an older decision was classified.
    hashes = {r[k]["sha256"] for r in plan["members"] for k in ("original", "receipt")}
    hashes.update(item["sha256"] for item in plan["assets"])
    require(len(hashes) == 26, "Duplicate artwork or receipt")
    for path in Path("production/portraits/keys").glob("*/owner-*.json"):
        if path.parent == Path(packet.KEYS):
            continue
        doc = parse(path.read_bytes())
        for group in doc.get("groups", [doc]):
            for row in group["decisions"]:
                require(row["person_id"] not in packet.PEOPLE and row["original"]["sha256"] not in hashes
                        and row.get("receipt", {}).get("sha256") not in hashes, "Prior decision or hold conflict")


def approval(packet, before, plan, charges, receipt_raw, doc):
    files = plan["assets"]
    evidence = doc["evidence"]
    first, last = (plan["members"][i]["name"] for i in (0, -1))
    quote = evidence["quote"].strip().casefold()
    require(re.fullmatch(r"(?:i )?approve (?:all (?:8|eight)(?: portraits| likenesses)?|"
                         + re.escape((first + " through " + last).casefold()) + r")[.!]?", quote)
            and evidence["channel"].strip() and date.fromisoformat(evidence["date"]).isoformat() == evidence["date"],
            "Use full review for other owner responses")
    rows = []
    for member, charge in zip(plan["members"], charges, strict=True):
        receipt = member["receipt"]
        fields = ("person_id", "name", "reference", "registry", "registry_blob", "profile_pointer",
                  "dispatch_id", "prompt_sha256")
        rows.append(dict({k: charge[k] for k in fields}, decision="owner_approved_likeness",
                         stage_id=charge["storage"]["stage_id"], creative_version=1, profile_version=1,
                         original=member["original"], receipt=dict(receipt, bytes=Path(receipt["path"]).stat().st_size)))
    expected = dict(owner="Mark Bentley", quote=evidence["quote"], date=evidence["date"],
                    channel=evidence["channel"], review_commit=before, people=list(packet.PEOPLE),
                    sheet_sha256=files[8]["sha256"], preview_sha256=files[9]["sha256"])
    pin = dict(path=packet.KEYS + "/receipt.json", sha256=digest(receipt_raw))
    require(same(doc, dict(scope=packet.SCOPE, verified_against=before, packet_receipt=pin,
                          evidence=expected, decisions=rows)), "Owner decision differs from the reviewed packet")


def check_plan(packet, rows, path, raw, sources, requests):
    plan = parse(raw)
    plan_commit = added(path)
    source = plan["source_commit"]
    require(set(plan) == {"schema", "packet_id", "source_commit", "members", "assets"}
            and type(plan["schema"]) is int and plan["schema"] == 1
            and match(SHA40, source) and git("show", "-s", "--format=%P", plan_commit) == source
            and producer.diff(plan_commit) == ["A\t" + str(path)], "Wrong plan boundary")
    producer.pinned(Path(producer.ACTIVE), source)
    producer.pinned(Path(packet.RELEASE), source)
    series_sheet.check_plan(packet, plan)
    files = sheet_checkpoint.expected(raw)
    for name, item in files.items():
        require(set(item) == {"key", "sha256", "size", "content_type"} and match(SHA64, item["sha256"])
                and type(item["size"]) is int
                and item["content_type"] == ("image/jpeg" if name == "comparison.jpg" else "image/png"),
                "Invalid planned output")
    charges, results, stamps = [], [], {}
    for i, member in enumerate(plan["members"]):
        person = packet.PEOPLE[i]
        charge_path = Path(packet.BASE) / "charges" / (person + ".json")
        receipt_path = Path(packet.BASE) / "receipts" / (person + ".json")
        charge_raw = producer.pinned(charge_path, source)
        receipt_raw = producer.pinned(receipt_path, source)
        charge, receipt = parse(charge_raw), parse(receipt_raw)
        stamp = charge["charged_at"]
        require(stamps.setdefault(sources[person], stamp) == stamp
                and same(charge, producer.record(packet, rows, person, stamp)), "Wrong charged prompt or time")
        expected = dict(person_id=person, name=charge["name"], reference=charge["reference"],
                        original=receipt["original"], charge=dict(path=str(charge_path), sha256=digest(charge_raw)),
                        receipt=dict(path=str(receipt_path), sha256=digest(receipt_raw)))
        evidence = receipt["verification"]
        require(same(expected, member) and sources[person] == evidence["source_commit"] == requests[i]["source_commit"]
                and requests[i]["request_id"] == evidence["request_id"], "Stale original charge or receipt")
        charges.append(charge)
        results.append(evidence)
    prior_decisions(packet, plan)
    return plan, plan_commit, charges, results


def check_receipt(packet, raw, source, plan, receipt, requests, grouped):
    rows = [item["verification"] for item in receipt["assets"]]
    issued = [requests[i] for i in range(8, 18)]
    require(len(rows) == 10 and all(req["source_commit"] == source for req in issued), "Wrong plan commit")
    if grouped:
        require(review_group.replay(raw, issued, rows) is None, "Incomplete group readbacks")
    else:
        require(sheet_checkpoint.next_slot(raw, issued, rows, producer.verified_request) is None,
                "Incomplete individual readbacks")
    saved = [dict(item, bucket=BUCKET, version_id=row["version_id"], verification=row)
             for item, row in zip(plan["assets"], rows, strict=True)]
    require(same(receipt, dict(schema=1, scope=packet.SCOPE, source_commit=plan["source_commit"],
                              asset_plan_sha256=digest(raw), members=plan["members"], assets=saved,
                              owner_review="pending")), "Changed receipt or owner status")
    return rows


def validate(env):
    kind, scope, before = event(env)
    packet, rows = producer.load(scope)
    grouped = review_group.enabled(packet)
    if "scripts/portrait_four.py" in parse(Path(packet.RELEASE).read_bytes())["pins"]:
        import portrait_four
        state = portrait_four.state
    else:
        state = producer.state
    charged, saved, sources, _ = state(packet)
    require(charged == saved == 8 and not producer.legacy.excluded(Path(packet.BASE)).intersection(rows),
            "Incomplete, previously charged or held roster")
    folder = Path(packet.KEYS)
    expected = list(FILES.values())[:list(FILES).index(kind)+1]
    paths = sorted(str(folder / name) for name in expected)
    history = git("log", "--full-history", "--no-renames", "--name-status", "--format=", "HEAD", "--", packet.KEYS)
    require(sorted(history.splitlines()) == ["A\t" + path for path in paths],
            "Unexpected sheet history, hold or earlier decision")
    requests = transaction_recovery.guide_requests(packet)
    require(set(requests) == set(range(8 if kind == "plan" else 18)), "Missing or extra request")
    path = folder / FILES["plan"]
    raw = path.read_bytes()
    plan, plan_commit, charges, results = check_plan(packet, rows, path, raw, sources, requests)
    if kind != "plan":
        receipt_raw = (folder / FILES["receipt"]).read_bytes()
        results.extend(check_receipt(packet, raw, plan_commit, plan, parse(receipt_raw), requests, grouped))
        if kind == "approve":
            approval(packet, before, plan, charges, receipt_raw, parse((folder / FILES[kind]).read_bytes()))
        pending = review_backlog.review(folder)["pending"]
        require(pending == ([] if kind == "approve" else list(packet.PEOPLE)), "Incorrect owner inbox")
    for key in ("request_id", "version_id", "ticket_sha256", "sha256", "verification_request_sha256"):
        require(len({row[key] for row in results}) == len(results), "Reused asset evidence")
    run_rows = results[:8] + (results[8::4] if grouped else results[8:])
    for field in ("_run", "_commit"):
        ids = [row[prefix + field] for row in run_rows for prefix in ("issuer", "verification")]
        require(len(set(ids)) == len(ids), "Repeated workflow evidence")
    paths = [producer.REQUESTS + row["request_id"] + ".json" for row in results]
    require(len({request["nonce"] for request in requests.values()}) == len(results)
            and len({parse(Path(path).read_bytes())["s3_request_id"] for path in paths}) == len(results),
            "Reused nonce or upload record")
    order = git("rev-list", "--reverse", "--topo-order", "--full-history", "HEAD", "--", *paths).splitlines()
    require(order == [row["verification_commit"] for row in run_rows], "Out-of-order verification history")
    return kind, scope


if __name__ == "__main__":
    print("Verified review metadata", *validate(os.environ))
