"""Select and run finite independent portrait batches; likeness review is asynchronous."""
import argparse
import json
from pathlib import Path

from jacob_trial import FirstPortraitBatch, assigned_identities, existing_original_ids, native_exchange, run
from portrait_queue import LEDGER, MANIFEST, REPO, PortraitQueue, q


def select_people(people, rows, max_calls=5, preferred=(), existing=()):
    q.require(type(max_calls) is int and 1 <= max_calls <= 10, "Batch limit must be 1 through 10")
    q.require(all(person in people for person in preferred), "Preferred identity is outside the manifest")
    assigned = assigned_identities(rows) | set(existing)
    ordered = dict.fromkeys((*preferred, *people))
    return [person for person in ordered if person not in assigned
            and people[person]["reason"] == "missing-first-candidate"][:max_calls]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    select = commands.add_parser("select", help="Read-only candidate plan; does not assign or generate")
    select.add_argument("--max-calls", type=int, default=5)
    select.add_argument("--prefer", nargs="*", default=[])
    execute = commands.add_parser("run", help="Consume one reviewed batch in this uninterrupted execution")
    execute.add_argument("expected_main")
    execute.add_argument("session")
    execute.add_argument("secret", type=Path)
    execute.add_argument("capability_dir", type=Path)
    execute.add_argument("--admission", type=Path, required=True)
    execute.add_argument("--people", nargs="+", required=True)
    execute.add_argument("--max-calls", type=int, default=5)
    args = parser.parse_args()
    queue = PortraitQueue(Path(__file__).resolve().parents[1])
    if args.command == "select":
        with queue.transition() as (ledger, people, head):
            result = {"source_commit": head, "people": select_people(people, ledger["assignments"],
                      args.max_calls, args.prefer, existing_original_ids(queue)), "max_calls": args.max_calls,
                      "manifest": queue.pin(MANIFEST), "ledger": queue.pin(LEDGER)}
    else:
        for options in ([], ["--push"]):
            q.require(q.git(queue.root, "remote", "get-url", *options, "origin") in
                      {"https://github.com/" + REPO + ".git", "git@github.com:" + REPO + ".git"},
                      "Require the canonical production origin")
        batch = FirstPortraitBatch(args.admission, tuple(args.people), args.max_calls)
        result = {"completed": run(queue, args.expected_main, args.session, args.secret.read_bytes(),
                                   args.capability_dir, native_exchange, batch=batch)}
    print(json.dumps(result))


if __name__ == "__main__":
    main()
