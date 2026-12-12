"""Engineering-only fixture. The private service directory owns a disposable bare ref."""
import os
import re
import subprocess
from contextlib import contextmanager
from pathlib import Path

from fixture_git import REF, REF_HOOK, _permit_transition, git
from watchdog_fixture import Recovery, require


class GitRecovery(Recovery):
    backend = "disposable-git"

    @property
    def bare(self):
        return self.path.parent / "engineering.git"

    def git_head(self):
        hook = Path(git(self.bare, "rev-parse", "--path-format=absolute",
                        "--git-path", "hooks/reference-transaction"))
        require(hook.is_file() and os.access(hook, os.X_OK) and hook.read_bytes() == REF_HOOK.encode(),
                "Missing trusted fixture hook")
        return git(self.bare, "rev-parse", "--verify", REF)

    @contextmanager
    def _change(self, expected, *, checkpoint_head=None):
        # A prepared no-op holds Git's actual ref lock across SQLite COMMIT,
        # including fake scheduler admission. EOF aborts it on normal exit.
        actual = self.git_head()
        with subprocess.Popen(["git", "-C", str(self.bare), "update-ref", "--stdin"],
                              stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True) as guard:
            try:
                guard.stdin.write(f"start\nupdate {REF} {actual} {actual}\nprepare\n")
                guard.stdin.flush()
                require(guard.stdout.readline() == "start: ok\n" and
                        guard.stdout.readline() == "prepare: ok\n", "Could not lock engineering head")
                with super()._change(expected) as (state, now):
                    require(not state.get("git_intent"), "Reconcile admitted Git publication first")
                    require((checkpoint_head or state["head"]) == actual, "Engineering ref moved")
                    yield state, now
                    require(state["head"] == actual, "Engineering ref moved")
            finally:
                guard.stdin.close()

    def _eligible(self, state, op):
        # Includes dispatch: reject stale input before calling the fake scheduler.
        require(self.git_head() == state["head"], "Stale engineering head")
        super()._eligible(state, op)

    def checkpoint(self, expected, head, op, **facts):
        # Only a verified forward ref observation may advance the stored branch.
        current = self.read()["head"]
        require(self.git_head() == head and git(self.bare, "merge-base", current, head) == current,
                "Unverified engineering head")
        super().checkpoint(expected, head, op, **facts)

    def publish(self, expected, op, token, head):
        """Commit admission before issuing a permit. Only finish() can clear the intent."""
        require(isinstance(head, str) and re.fullmatch("[0-9a-f]{40}", head), "Invalid Git candidate")
        with self._change(expected) as (state, _):
            parent = state["head"]
            attempt = self._admit_publication(state, op, token, head)
            require(git(self.bare, "rev-list", "--parents", "-1", head) == f"{head} {parent}",
                    "Candidate must be an exact direct child")
            require(git(self.bare, "diff-tree", "--no-commit-id", "--name-only", "-r", parent, head)
                    == "engineering.txt" and git(self.bare, "ls-tree", head, "engineering.txt")
                    .startswith("100644 blob "), "Candidate exceeds disposable engineering scope")
            state["git_intent"] = dict(parent=parent, child=head, operation=op,
                                       fence=attempt["fence"], revision=expected + 1)
        self.finish(expected + 1)

    def finish(self, expected):
        # Recovery CAS serializes all service permit issuers. A stopped publisher
        # may leave its exact permit on disk. Only this committed intent can reuse it.
        with super()._change(expected) as (state, _):
            intent = state.get("git_intent")
            require(intent and intent["revision"] == expected, "No matching Git intent")
            parent, child = intent["parent"], intent["child"]
            attempt = state["operations"][intent["operation"]]["attempts"][-1]
            require(attempt["fence"] == intent["fence"] and state["head"] == parent, "Intent mismatch")
            actual = self.git_head()
            require(actual in (parent, child), "Divergent Git ref: reconciliation required")
            orphan = self.bare / "fixture-permits" / f"{parent}-{child}"
            orphan.unlink(missing_ok=True)
            if actual == parent:
                with _permit_transition(self.bare, parent, child):
                    git(self.bare, "update-ref", REF, child, parent)
            require(self.git_head() == child, "Publication acknowledgement uncertain")
            attempt["published"] = child
            state["head"] = child
            state["heads"].append(child)
            del state["git_intent"]
