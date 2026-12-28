"""Fast lane for one append-only handoff on the guide's main branch."""
import json
import os
import re
import subprocess

from media_guard import check_proposal, MARKER

PATH = "docs/CURRENT-HANDOFF.md"
TITLE = "# Current handoff — Visual Bible Guide\n\n"


def git(*args):
    return subprocess.check_output(["git", "--no-replace-objects", *args])


def check(ok, reason):
    if not ok:
        raise ValueError(reason)


def validate(env):
    before, head = env["PUSH_BEFORE"], env["GITHUB_SHA"]
    check(env["GITHUB_EVENT_NAME"] == "push" and env["GITHUB_REF"] == "refs/heads/main"
          and all(re.fullmatch("[0-9a-f]{40}", x) for x in (before, head))
          and git("rev-parse", "HEAD").strip().decode() == head
          and git("show", "-s", "--format=%P", head).strip().decode() == before
          and git("show", "-s", "--format=%s", head).startswith(b"S3 handoff - "),
          "Require exact single-commit main push")
    diff = git("diff", "--raw", "--no-renames", "--no-abbrev", "-z", before, head, "--")
    check(re.fullmatch(rb":100644 100644 [0-9a-f]{40} [0-9a-f]{40} M\0"
                       + re.escape(PATH.encode()) + rb"\0", diff)
          and git("ls-tree", head, "--", MARKER).startswith(b"100644 blob "),
          "Require only a regular handoff update and permanent media guard")
    old, new = (git("show", sha + ":" + PATH).decode("utf-8") for sha in (before, head))
    check(old.startswith(TITLE + "## ") and new.startswith(TITLE)
          and new.endswith(old[len(TITLE):]), "Preserve the entire earlier handoff")
    added = new[len(TITLE):len(new)-len(old)+len(TITLE)]
    heading, _, body = added.partition("\n\n")
    check(0 < len(added.encode()) <= 32768 and added.endswith("\n\n")
          and re.fullmatch(r"## [^\n]+", heading) and body.strip()
          and not re.search(r"^#{1,2} ", body, re.M), "Expected one new handoff section")
    check_proposal(json.dumps([dict(path=PATH, mode="100644", type="blob", content=new)],
                              ensure_ascii=False).encode())


if __name__ == "__main__":
    validate(os.environ)
    print("Verified single handoff section with previous text intact")
