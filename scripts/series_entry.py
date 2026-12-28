"""Replay inherited transactions while preserving the frozen series producers."""
from pathlib import Path
import sys

import packet_history
import series_producer as producer
import series_sheet as sheet
from series_protocol import SHA40, match, parse, require

git = producer.git


def history(head, paths):
    """All real events, oldest first. Only one side of a merge may have advanced."""
    paths = tuple(map(str, paths))
    require(paths and git("rev-parse", "--is-shallow-repository") == "false", "Full path history required")

    def same(left, right):
        return not git("diff", "--no-ext-diff", "--no-renames", "--raw", left, right, "--", *paths)

    # %P gives the actual parents. Path-limited --parents can rewrite them.
    log = git("log", "--full-history", "--topo-order", "--reverse", "--format=%H %P",
              head, "--", *paths)
    events = []
    for line in log.splitlines():
        commit, *parents = line.split()
        if len(parents) < 2:
            if events:
                require(git("merge-base", events[-1], commit) == events[-1] and
                        same(events[-1], parents[0]), "Divergent or discarded transaction history")
            events.append(commit)
            continue
        require(len(parents) == 2, "Ambiguous merge")
        base = git("merge-base", "--all", *parents)
        require(match(SHA40, base), "Ambiguous common ancestor")
        # Matching the winning parent alone is insufficient. The other branch
        # must have no events, including changes later reverted or discarded.
        require(any(same(commit, inherited) and same(base, other)
                    and not git("rev-list", "--full-history", "-1", base + ".." + other, "--", *paths)
                    for inherited, other in (parents, parents[::-1])), "Merge changed or discarded transactions")
    require(not events or same(events[-1], head), "Final path tree differs from recorded history")
    return events


def state(packet):
    revisions = history("HEAD", (packet.BASE + "/charges", packet.BASE + "/receipts"))
    return packet_history.replay(((rev, producer.diff(rev)) for rev in revisions), packet)


def legacy_state(packet):
    pins = parse(Path(packet.RELEASE).read_bytes())["pins"]
    require("scripts/portrait_four.py" not in pins, "Use the pinned wave route")
    return state(packet)


def validate(before, head):
    """Preserve the original pair validator dispatch and every transaction check."""
    import s3_pair
    name = producer.diff(head)[0].split("\t")[1]
    if name.startswith(producer.REQUESTS):
        scope = parse(Path(name).read_bytes())["request"]["asset"]["scope"]
    else:
        scope = name.split("/")[2]
    if scope == s3_pair.SCOPE:
        return s3_pair.validate(before, head)
    return producer.main(scope, "validate", before, head)


def main():
    # Only the process-local command wrapper redirects the two pinned imports.
    original = producer.state, sheet.state
    try:
        producer.state = sheet.state = legacy_state
        if sys.argv[1] == "validate":
            validate(*sys.argv[2:])
        elif sys.argv[1].startswith("--"):
            sheet.main()
        else:
            producer.main(*sys.argv[1:])
    finally:
        producer.state, sheet.state = original


if __name__ == "__main__":
    main()
