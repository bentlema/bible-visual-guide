"""Opt-in original transactions. No AWS, image-generation or Git write operations."""
import argparse
from datetime import datetime, timezone
from io import BytesIO
from pathlib import Path
import secrets
import sys
import uuid

import series_producer as producer
import series_protocol as protocol
import series_sheet as sheet
from series_producer import git, digest, require, parse, pinned, outside_repo, transactions
from verify_review_group import PINS

PIN = "scripts/portrait_four.py"
SUBJECT = "S3 four - "
MINIMUM = {2: 727, 4: 1200}


def enabled(packet):
    raw = Path(packet.RELEASE).read_bytes()
    require(digest(raw) == packet.sha, "Changed release")
    pins = parse(raw)["pins"]
    if PIN not in pins:
        return False
    require(PINS.issubset(pins) and all(digest(Path(p).read_bytes()) == pins[p]
                                        for p in PINS | {PIN}), "Stale production tooling")
    return True


def replay(events, packet):
    """One immutable charge commit per wave, then one receipt per member in order."""
    charged = saved = 0
    sources, starts = {}, {}
    for commit, changes in events:
        require(saved < 8, "Packet complete")
        if charged == saved:
            width = len(changes)
            require((width == 4 and charged in (0, 4)) or
                    (width == 2 and charged in (0, 2, 4, 6)), "Invalid wave boundary")
            people, folder = packet.PEOPLE[charged:charged+width], "charges"
            for person in people:
                sources[person], starts[person] = commit, charged
            charged += width
        else:
            people, folder = packet.PEOPLE[saved:saved+1], "receipts"
            saved += 1
        expected = sorted(f"A\t{packet.BASE}/{folder}/{person}.json" for person in people)
        require(changes == expected, "Out-of-order, mixed or repeated wave")
    return charged, saved, sources, starts


def state(packet):
    if not enabled(packet):
        return producer.state(packet)
    require(git("rev-parse", "--is-shallow-repository") == "false", "Full history required")
    revisions = git("rev-list", "--reverse", "--full-history", "HEAD", "--",
                    packet.BASE + "/charges", packet.BASE + "/receipts").splitlines()
    for rev in revisions:
        require(protocol.match(protocol.SHA40, git("show", "-s", "--format=%P", rev))
                and git("show", "-s", "--format=%s", rev).startswith(SUBJECT), "Wrong wave commit")
    return replay(((rev, producer.diff(rev)) for rev in revisions), packet)


def budget(width, charged, available, remaining, estimate):
    """Use fresh Coordinator totals and seconds left including closeout."""
    require(width in MINIMUM and all(type(x) is int for x in (charged, available, remaining, estimate))
            and 0 <= charged <= 24 - width and available >= width
            and 0 < estimate and max(MINIMUM[width], estimate) + 180 <= remaining <= 1500,
            "Insufficient call capacity or time including closeout")


def audit(packet, rows):
    require(enabled(packet), "Use the pinned legacy route")
    charged, saved, sources, starts = state(packet)
    base = Path(packet.BASE)
    stamps, hashes = {}, set()
    for i, person in enumerate(packet.PEOPLE[:charged]):
        path = base / "charges" / (person + ".json")
        charge = parse(pinned(path, sources[person]))
        stamp = charge["charged_at"]
        require(stamps.setdefault(starts[person], stamp) == stamp
                and charge == producer.record(packet, rows, person, stamp), "Wrong charge or wave timestamp")
        if i < saved:
            original = producer.verify_saved(base, person)
            receipt = parse((base / "receipts" / path.name).read_bytes())
            require(receipt["verification"]["source_commit"] == sources[person]
                    and original["sha256"] not in hashes, "Repeated or stale original")
            hashes.add(original["sha256"])
    return charged, saved, sources, hashes


def requests(packet, saved, pending, candidate=None):
    """Reject an omitted request, a second outstanding ticket or reused image."""
    folder = producer.REQUESTS
    tracked = git("ls-files", "--", folder).splitlines()
    log = git("log", "--full-history", "--no-renames", "--name-status", "--format=",
              "HEAD", "--", folder).splitlines()
    require(sorted(log) == sorted("A\t" + p for p in tracked), "Edited or removed verification request")
    slots = set()
    for path in tracked:
        req = parse(Path(path).read_bytes())["request"]
        require(Path(path).stem == req["request_id"], "Request ID mismatch")
        if candidate and req != candidate:
            require(protocol.target(req)[0] != protocol.target(candidate)[0] and
                    req["sha256"] != candidate["sha256"], "Repeated original or request")
        if req["asset"].get("scope") == packet.SCOPE:
            slot = packet.ordinal(req)
            require(slot not in slots, "Repeated portrait request")
            slots.add(slot)
    require(slots == set(range(saved + int(pending))), "Missing or outstanding verification request")


def eligible(packet, rows):
    producer.check_archived_recovery()
    require(not producer.legacy.excluded(Path(packet.BASE)).intersection(rows), "Existing attempt or hold")


def prepare(packet, rows, people, *, charged, available, remaining, estimate, write=False):
    width = len(people)
    budget(width, charged, available, remaining, estimate)
    require(git("rev-parse", "HEAD") == git("rev-parse", "origin/main")
            and not git("status", "--porcelain", "--untracked-files=all"), "Refresh clean main")
    count, saved, _, _ = audit(packet, rows)
    require(count == saved and count < 8 and count % width == 0 and
            tuple(people) == packet.PEOPLE[count:count+width], "Not the next complete wave")
    eligible(packet, rows)
    requests(packet, saved, False)
    stamp = datetime.now(timezone.utc).isoformat()
    batch = [(Path(packet.BASE) / "charges" / (p + ".json"),
              transactions.encoded(producer.record(packet, rows, p, stamp))) for p in people]
    if write:
        for path, data in batch:
            transactions.create(path, data)
    return [str(path) for path, _ in batch]


def next_member(packet, rows, person, pending):
    charged, saved, sources, hashes = audit(packet, rows)
    require(saved < charged and packet.PEOPLE[saved] == person, "Spent or out-of-order portrait")
    requests(packet, saved, pending)
    commit = sources[person]
    path = Path(packet.BASE) / "charges" / (person + ".json")
    return commit, pinned(path, commit), hashes


def source_request(packet, rows, person, source, commit):
    from PIL import Image
    expected, raw, hashes = next_member(packet, rows, person, False)
    require(commit == expected, "Wrong charge commit")
    data = outside_repo(Path(source)).read_bytes()
    with Image.open(BytesIO(data)) as image:
        require(image.format == "PNG", "Preserve original PNG bytes")
        image.load()
    sha = digest(data)
    require(sha not in hashes, "Duplicate packet original")
    req = dict(schema=1, purpose="production-asset-upload", request_id=str(uuid.uuid4()),
               nonce=secrets.token_hex(32), sha256=sha, size=len(data), content_type="image/png",
               asset=dict(kind="portrait", scope=packet.SCOPE, person_id=person,
                          stage_id=packet.STAGES[person], creative_version=1),
               source_commit=commit, source_sha256=digest(raw))
    require(protocol.validate_provenance(req, raw) == producer.route(packet, person)["key"],
            "Wrong original route")
    requests(packet, packet.PEOPLE.index(person), False, req)
    return req


def finalize(packet, rows, person, verification_request, evidence):
    source, raw, hashes = next_member(packet, rows, person, True)
    vr, result = producer.verified_request(parse(Path(evidence).read_bytes()))
    req = vr["request"]
    require(digest(Path(verification_request).read_bytes()) == result["verification_request_sha256"]
            and packet.ordinal(req) == packet.PEOPLE.index(person) and req["source_commit"] == source
            and req["sha256"] not in hashes, "Wrong verification evidence")
    key = protocol.validate_provenance(req, raw)
    charge = parse(raw)
    record = dict(schema=1, person_id=person, profile_version=1, dispatch_id=charge["dispatch_id"],
                  charge_sha256=digest(raw), origin_url="https://github.com/bentlema/bible-visual-guide/commit/" + source,
                  original=dict(backend="s3", bucket=protocol.BUCKET, key=key, version_id=vr["version_id"],
                                bytes=req["size"], sha256=req["sha256"], content_type=req["content_type"]),
                  verification=result, owner_review="pending", saved_at=datetime.now(timezone.utc).isoformat())
    producer.verify_record(charge, record)
    path = Path(packet.BASE) / "receipts" / (person + ".json")
    transactions.create(path, transactions.encoded(record))
    return path


def validate(before, head):
    require(git("rev-parse", "HEAD") == head and protocol.match(protocol.SHA40, before)
            and git("show", "-s", "--format=%P", head) == before
            and git("show", "-s", "--format=%s", head).startswith(SUBJECT), "Wrong push")
    changes = producer.diff(head)
    require(len(changes) in (1, 2, 4), "Wrong transaction width")
    for change in changes:
        action, name = change.split("\t")
        require(action == "A" and git("ls-tree", head, "--", name).startswith("100644 blob "),
                "Only new regular metadata")
    path = changes[0].split("\t")[1]
    pending = path.startswith(producer.REQUESTS)
    if pending:
        vr, _ = producer.verifier.read_request(dict(producer.verifier.CONTEXT, PUSH_BEFORE=before, GITHUB_SHA=head))
        req = vr["request"]
        scope = req["asset"]["scope"]
    else:
        scope = path.split("/")[2]
    packet, rows = producer.load(scope)
    charged, saved, sources, hashes = audit(packet, rows)
    requests(packet, saved, pending, req if pending else None)
    if pending:
        require(saved < charged and packet.ordinal(req) == saved and
                req["source_commit"] == sources[packet.PEOPLE[saved]] and req["sha256"] not in hashes,
                "Wrong or repeated verification slot")
    elif path.startswith(packet.BASE + "/charges/"):
        eligible(packet, rows)
    else:
        require(path.startswith(packet.BASE + "/receipts/"), "Wrong transaction type")
    print("Verified original metadata", charged, "charged", saved, "saved")


def complete(scope):
    packet, rows = producer.load(scope)
    require(audit(packet, rows)[:2] == (8, 8), "Eight verified originals required")
    return packet, rows


def build(scope, source_commit, scratch, output):
    from PIL import Image
    from new_book_portrait_keys import labeled
    from portrait_key import render
    from verify_s3_sheet import verify_pixels

    packet, rows = complete(scope)
    scratch, output = outside_repo(Path(scratch)), outside_repo(Path(output))
    target = Path(packet.KEYS) / "asset-plan.json"
    require(git("rev-parse", "HEAD") == source_commit == git("rev-parse", "origin/main")
            and not git("rev-list", "-1", "--full-history", "HEAD", "--", str(target))
            and not target.exists(), "Stale checkout or spent plan")
    members, items = [], []
    for person in packet.PEOPLE:
        member, item = sheet.local_member(scope, Path(packet.BASE), rows[person], scratch, source_commit)
        members.append(member)
        items.append(item)
    require(len({m["original"]["sha256"] for m in members}) == 8, "Duplicate original")
    output.mkdir(mode=0o700, parents=True, exist_ok=False)
    keys = [labeled(output, item) for item in items]
    w, h = max(k.width for k in keys), max(k.height for k in keys)
    comparison = Image.new("RGB", (3*w, 3*h), "#faf6ed")
    for i, key in enumerate(keys):
        comparison.paste(key, (i%3*w+(w-key.width)//2, i//3*h))
    comparison.save(output / "comparison.jpg", quality=95, subsampling=0, optimize=True)
    render(Path.cwd(), items, output / "preview.png")
    verify_pixels(items, output)
    assets = []
    for stem in packet.FILES:
        ext, mime = ("jpg", "image/jpeg") if stem == "comparison" else ("png", "image/png")
        data = (output / f"{stem}.{ext}").read_bytes()
        require(protocol.signature_matches(data, mime), "Derived image type")
        assets.append(dict(key=f"people/comparison-keys/{packet.book}/{scope}/{stem}/v001/original.{ext}",
                           size=len(data), sha256=digest(data), content_type=mime))
    plan = dict(schema=1, packet_id=scope, source_commit=source_commit, members=members, assets=assets)
    sheet.check_plan(packet, plan)
    transactions.create(target, transactions.encoded(plan))
    return target


def main(scope, mode, *args):
    if mode == "build":
        print(build(scope, *args))
        return
    packet, rows = producer.load(scope)
    if mode == "status":
        charged, saved, _, _ = audit(packet, rows)
        print(scope, charged, "charged", saved, "saved", packet.PEOPLE[saved:charged])
    elif mode in ("admit", "charge"):
        parser = argparse.ArgumentParser()
        for field in ("charged", "available", "remaining", "estimate"):
            parser.add_argument("--" + field, type=int, required=True)
        parser.add_argument("people", nargs="+")
        print(*prepare(packet, rows, **vars(parser.parse_args(args)), write=mode == "charge"), sep="\n")
    elif mode == "prepare-request":
        person, source, commit, output = args
        request = source_request(packet, rows, person, source, commit)
        transactions.create(outside_repo(Path(output)), transactions.encoded(request))
    elif mode == "finalize":
        print(finalize(packet, rows, *args))
    else:
        raise ValueError("Unknown mode")


def legacy_check(head):
    # A pair hint cannot shorten replay of a new-format transaction.
    path = producer.diff(head)[0].split("\t")[1]
    if path.startswith(producer.REQUESTS):
        scope = parse(Path(path).read_bytes())["request"]["asset"]["scope"]
    else:
        scope = path.split("/")[2]
    for item in parse(Path(producer.ACTIVE).read_bytes())["packets"]:
        if item["scope"] == scope:
            packet, _ = producer.load(scope)
            require(not enabled(packet), "Wave validator required")
            return


if __name__ == "__main__":
    if sys.argv[1] == "legacy-check":
        legacy_check(sys.argv[2])
    elif sys.argv[1] == "validate":
        validate(*sys.argv[2:])
    else:
        main(*sys.argv[1:])
