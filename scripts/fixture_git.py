"""Trusted Git plumbing shared by the disposable fixtures."""
from contextlib import contextmanager
import subprocess

REF = "refs/heads/portrait-fixture"


def git(root, *args):
    return subprocess.check_output(["git", "-C", str(root), *map(str, args)], text=True).strip()


# Local fixture administrator provisions this hook after creating the initial ref.
# Direct filesystem/config writes by an administrator are outside the fixture trust boundary.
REF_HOOK = """#!/bin/sh
[ "$1" = prepared ] || exit 0
while read -r old new ref; do
    [ "$ref" = refs/heads/portrait-fixture ] || exit 1
    [ "$old" != "$new" ] || continue  # prepared compare-and-lock, no ref movement
    [ "$(git rev-list --parents -n 1 "$new")" = "$new $old" ] || exit 1
    permits=$(git rev-parse --git-path fixture-permits) || exit 1
    [ -f "$permits/$old-$new" ] || exit 1
done
"""


@contextmanager
def _permit_transition(bare, old, new):
    """Local fixture service only. Git clients cannot create bare-directory permits."""
    permits = bare / "fixture-permits"
    permits.mkdir(mode=0o700, exist_ok=True)
    permit = permits / (old + "-" + new)
    permit.touch(mode=0o600, exist_ok=False)
    try:
        yield
    finally:
        permit.unlink()
