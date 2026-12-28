"""Verify an ordered 4/4/2 review group. No issuance, uploading or retrying."""
import json
import os
import re
import subprocess
import sys

from series_policy import Packet, digest
from series_protocol import SHA40, match, parse, require, validate_provenance
import verify_series_asset as single

ACTIVE = "production/portraits/active-s3.json"
REQUESTS = "publication/production-verification-requests/"
PINS = {"scripts/verify_review_group.py", "scripts/review_group.py"}
SUBJECT = re.compile(r"Verify review group ([a-z0-9-]+) ([048])")


def git(*args):
    return subprocess.check_output(["git", "--no-replace-objects", *args])


def blob(commit, path):
    require(git("ls-tree", commit, "--", path).startswith(b"100644 blob "), "Missing regular file")
    return git("show", commit + ":" + path)


def check_single(request, head):
    """A grouped release cannot fall back to singleton derived requests."""
    asset = request["asset"]
    if asset["kind"] == "comparison":
        scope = asset["packet_id"]
        release = parse(blob(head, "production/portraits/" + scope + "/batch-release.json"))
        require(not PINS.intersection(release["pins"]), "Group required for this sheet")


def history(head, plan):
    """Bind each immutable request and the plan to a single addition, including side history."""
    paths = (REQUESTS, plan, plan.removesuffix("asset-plan.json") + "receipt.json")
    actual = git("ls-tree", "-r", "--name-only", head, "--", *paths).decode().splitlines()
    log = git("log", "--full-history", "--reverse", "--topo-order", "--no-renames",
              "--name-status", "--format=%H", head, "--", *paths)
    added = {}
    for line in log.decode().splitlines():
        if match(SHA40, line):
            commit = line
        elif line:
            status, name = line.split("\t")
            require(status == "A" and name not in added and (name == plan or single.PATH.fullmatch(name)),
                    "Finalized, edited, removed or repeated request or plan")
            added[name] = commit
    require(plan in added and sorted(added) == sorted(actual), "Incomplete guide history")
    return added


def requests(head, paths, env):
    """Read just the small public metadata blobs in one Git process."""
    names = list(paths)
    query = "".join(head + ":" + name + "\n" for name in names).encode()
    data = subprocess.check_output(["git", "--no-replace-objects", "cat-file", "--batch"], input=query)
    offset = 0
    for name in names:
        start = data.index(b"\n", offset) + 1
        _, kind, size = data[offset:start].split()
        end = start + int(size)
        require(kind == b"blob" and data[end:end+1] == b"\n", "Unexpected request blob")
        raw = data[start:end]
        yield name, single.validate(name, raw, env), digest(raw)
        offset = end + 1
    require(offset == len(data), "Invalid request list")


def check_plan(head, packet, raw):
    doc = parse(raw)
    require(doc["packet_id"] == packet.SCOPE and
            [m["person_id"] for m in doc["members"]] == list(packet.PEOPLE) and
            [a["key"].split("/")[-3] for a in doc["assets"]] == list(packet.FILES) and
            len({a["sha256"] for a in doc["assets"]}) == 10, "Changed plan or roster")
    for member in doc["members"]:
        for kind in ("charge", "receipt"):
            path = f"{packet.BASE}/{kind}s/{member['person_id']}.json"
            data = blob(head, path)
            require(member[kind] == {"path": path, "sha256": digest(data)}, "Changed input")
            if kind == "receipt":
                require(parse(data)["original"] == member["original"], "Changed original")


def check_push(commit, parent, scope, start, names):
    require(match(SHA40, parent) and git("show", "-s", "--format=%P", commit).decode().strip() == parent
            and git("show", "-s", "--format=%s", commit).decode().rstrip("\n") ==
            f"Verify review group {scope} {start}", "Wrong parent or subject")
    diff = git("diff", "--name-status", "--no-renames", "-z", parent, commit, "--")
    require(diff == b"".join(b"A\0" + n.encode() + b"\0" for n in sorted(names))
            and all(git("ls-tree", commit, "--", n).startswith(b"100644 blob ") for n in names),
            "Only new regular verification requests allowed")


def read_group(env):
    """Offline replay at the triggering commit. Check run success separately via GitHub."""
    before, head = env["PUSH_BEFORE"], env["GITHUB_SHA"]
    require(match(SHA40, head) and match(SHA40, before)
            and all(env.get(k) == v for k, v in single.CONTEXT.items())
            and git("rev-parse", "--is-shallow-repository").strip() == b"false",
            "Invalid event or incomplete history")
    subject = SUBJECT.fullmatch(git("show", "-s", "--format=%s", head).decode().rstrip("\n"))
    require(subject, "Invalid group subject")
    scope, start = subject[1], int(subject[2])
    packet = Packet(scope, parse(blob(head, ACTIVE)))
    release = packet.release(lambda name: blob(head, name))
    require(PINS.issubset(release["pins"]), "Unreviewed group tooling")
    plan = packet.KEYS + "/asset-plan.json"
    added = history(head, plan)
    source = added.pop(plan)
    raw = blob(head, plan)
    check_plan(head, packet, raw)
    require(blob(source, plan) == raw and digest(blob(source, packet.RELEASE)) == packet.sha,
            "Source plan or release changed")
    assets = parse(raw)["assets"]
    groups = {}
    seen = set()
    issuers = {}
    for path, record, sha in requests(head, added, env):
        req = record["request"]
        commit = added[path]
        for value in (req["nonce"], record["ticket_sha256"], record["version_id"], record["s3_request_id"]):
            require(value not in seen, "Replayed nonce, ticket or upload")
            seen.add(value)
        for field in ("issuer_run", "issuer_commit"):
            require(issuers.setdefault(record[field], commit) == commit, "Replayed issuer")
        if req["asset"].get("packet_id") != scope:
            continue
        slot = packet.ordinal(req) - 8
        require(req["source_commit"] == source and digest(blob(commit, path)) == sha and
                validate_provenance(req, raw) == assets[slot]["key"],
                "Wrong source or plan slot")
        groups.setdefault(commit, []).append((slot, path, record, sha))

    # No holes, previously issued members, singleton fallback or unrelated files.
    require(len(groups) == 1 + start // 4 and list(groups)[-1] == head, "Missing or extra group")
    previous = source
    for index, (commit, rows) in enumerate(groups.items()):
        offset = index * 4
        rows.sort(key=lambda row: row[0])
        require([r[0] for r in rows] == list(range(offset, min(offset + 4, 10)))
                and len({(r[2]["issuer_commit"], r[2]["issuer_run"]) for r in rows}) == 1,
                "Incomplete group, wrong order or mixed issuer")
        parent = before if commit == head else git("show", "-s", "--format=%P", commit).decode().strip()
        check_push(commit, parent, scope, offset, [r[1] for r in rows])
        subprocess.run(["git", "--no-replace-objects", "merge-base", "--is-ancestor", previous, parent],
                       check=True)
        previous = commit
    return [(row, sha) for _, _, row, sha in groups[head]]


def validate(env):
    require(git("rev-parse", "HEAD").decode().strip() == env["GITHUB_SHA"], "Wrong checkout")
    return read_group(env)


def verify(env):
    rows = validate(env)
    results = []
    for record, sha in rows:
        result = single.verify(record, env)
        result.update(verification_commit=env["GITHUB_SHA"], verification_request_sha256=sha)
        results.append(result)
        print("Verified", len(results), "of", len(rows), record["request"]["request_id"], file=sys.stderr)
    return results


if __name__ == "__main__":
    if sys.argv[1:] == ["validate"]:
        print("Validated ordered group of", len(validate(os.environ)), "review assets")
    elif sys.argv[1:] == ["single"]:
        record, _ = single.read_request(os.environ)
        check_single(record["request"], os.environ["GITHUB_SHA"])
        print("Validated exact production request:", record["request"]["request_id"])
    elif sys.argv[1:] == ["verify"]:
        print(json.dumps(verify(os.environ), indent=2))
    else:
        raise SystemExit("Expected single, validate or verify")
