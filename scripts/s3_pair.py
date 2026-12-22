"""Two adjacent, single-attempt portraits. No image, network or publication calls."""
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

import packet_history
import s3_numbers_packet as producer
from production_asset_protocol import parse, require, target
from production_batch import BASE, PEOPLE, SCOPE, digest, ordinal, release

ROOT = Path(BASE)
REQUESTS = "publication/production-verification-requests/"


def git(*args):
    return subprocess.check_output(["git", "--no-replace-objects", *args], text=True).strip()


def diff(commit):
    return git("diff-tree", "--no-commit-id", "--no-renames", "--name-status",
               "-r", commit).splitlines()


def state():
    require(git("rev-parse", "--is-shallow-repository") == "false", "Need commit history")
    revisions = git("rev-list", "--reverse", "--full-history", "HEAD", "--",
                    BASE+"/charges", BASE+"/receipts").splitlines()
    events = [(rev, diff(rev)) for rev in revisions]
    return packet_history.replay(events)


def record(rows, person, stamp):
    require(datetime.fromisoformat(stamp).utcoffset() == timezone.utc.utcoffset(None),
            "UTC charge required")
    row = rows[person]
    return dict(row, scope=SCOPE, dispatch_id=f"{SCOPE}-{person}-v1",
                prompt_sha256=digest(row["prompt"].encode()), charged_at=stamp,
                storage=producer.approved_storage(SCOPE, rows, ROOT, person))


def prepare(first, second, *, write=False):
    require(git("rev-parse","HEAD") == git("rev-parse","refs/remotes/origin/main")
            and not git("status","--porcelain","--untracked-files=all"), "Refresh clean main")
    charged, saved, _, _ = state()
    require(charged == saved and charged in (2,4,6)
            and PEOPLE[charged:charged+2] == (first,second), "Not next complete pair")
    rows = producer.qualification(SCOPE)
    producer.admit(SCOPE,rows,ROOT,first)
    release(lambda name: producer.pinned(Path(name),git("rev-parse","HEAD")))
    stamp = datetime.now(timezone.utc).isoformat()
    items = []
    for person in (first,second):
        path = ROOT/"charges"/(person+".json")
        require(not path.exists() and not git("rev-list","--full-history","-1","HEAD","--",
                str(path),str(ROOT/"receipts"/path.name)), "Spent identity")
        items.append((path, producer.transactions.encoded(record(rows,person,stamp))))
    if write:
        for path, raw in items:
            producer.transactions.create(path,raw)
    return [path for path,_ in items]


def validate(before, head):
    require(git("rev-parse","HEAD") == head and git("show","-s","--format=%P",head) == before,
            "Expected a single-parent push")
    changes = diff(head)
    require(1 <= len(changes) <= 2, "Wrong transaction width")
    for change in changes:
        action, name = change.split("\t")
        require(action == "A" and git("ls-tree",head,"--",name).startswith("100644 blob "),
                "Only new regular metadata")
    release(lambda name: Path(name).read_bytes())
    rows = producer.qualification(SCOPE)
    charged, saved, sources, starts = state()
    require(2 <= saved <= charged <= 8, "Incorrect packet state")
    hashes = set()
    for i, person in enumerate(PEOPLE[:charged]):
        raw = (ROOT/"charges"/(person+".json")).read_bytes()
        obj = parse(raw)
        require(obj == record(rows,person,obj["charged_at"]), "Unexpected charge")
        if starts[person] != i:
            sibling = PEOPLE[i-1]
            first = parse((ROOT/"charges"/(sibling+".json")).read_bytes())
            require(first["charged_at"] == obj["charged_at"], "Different pair timestamps")
        if i < saved:
            image = producer.verify_saved(ROOT,person)
            receipt = parse((ROOT/"receipts"/(person+".json")).read_bytes())
            require(receipt["verification"]["source_commit"] == sources[person]
                    and image["sha256"] not in hashes, "Invalid or duplicate save")
            hashes.add(image["sha256"])
    name = changes[0].split("\t")[1]
    if name.startswith(REQUESTS):
        vr, _ = producer.verifier.read_request(dict(producer.verifier.CONTEXT,
                                                    PUSH_BEFORE=before,GITHUB_SHA=head))
        req = vr["request"]
        i = ordinal(req)
        require(saved <= i < charged and req["source_commit"] == sources[PEOPLE[i]]
                and req["sha256"] not in hashes, "Invalid request slot")
        for other in Path(REQUESTS).glob("*.json"):
            if str(other) != name:
                previous = parse(other.read_bytes())["request"]
                require(target(previous)[0] != target(req)[0] and previous["sha256"] != req["sha256"],
                        "Repeated creative or image")
    else:
        require(name.startswith((BASE+"/charges/",BASE+"/receipts/")), "Unknown transaction")
        if name.startswith(BASE+"/charges/"):
            require(len(changes) == 2, "Expected paired charge")
            producer.check_archived_recovery()
    print("Verified S3 metadata",charged,"charged",saved,"saved")


if __name__ == "__main__":
    mode, left, right = sys.argv[1:]
    if mode == "validate":
        name = diff(right)[0].split("\t")[1]
        if name.startswith(REQUESTS):
            asset = parse(Path(name).read_bytes())["request"]["asset"]
            scope = asset.get("scope") or asset.get("packet_id")
        else:
            scope = name.split("/")[2]
        if scope == SCOPE:
            validate(left,right)
        else:
            import series_producer
            series_producer.main(scope, "validate", left, right)
    else:
        require(mode in ("admit","charge"), "Unknown operation")
        for path in prepare(left,right,write=mode=="charge"):
            print(path)
