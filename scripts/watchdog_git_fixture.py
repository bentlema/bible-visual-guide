"""Engineering-only fixture. The private service directory owns a disposable bare ref."""
import os
import hashlib
import re
import fcntl
from contextlib import contextmanager
from pathlib import Path

from fixture_git import REF, REF_HOOK, _permit_transition, git
from watchdog_fixture import Recovery, canonical, require, transaction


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
    def _lock_owner(self):
        # POSIX files-ref fixture only. A stable private inode identifies our
        # hard link and flock proves no other service owner still holds it.
        require(git(self.bare, "rev-parse", "--show-ref-format") == "files",
                "Engineering fixture requires Git files ref storage")
        marker = self.path.parent / "engineering-ref-owner"
        lock = self.bare / (REF + ".lock")
        with marker.open("ab") as owner:
            fcntl.flock(owner, fcntl.LOCK_EX)
            if lock.exists() and os.path.samestat(os.fstat(owner.fileno()), lock.lstat()):
                lock.unlink()
            yield marker, lock

    @contextmanager
    def _change(self, expected, *, checkpoint_head=None):
        with self._lock_owner() as (marker, lock):
            try:
                os.link(marker, lock)
            except FileExistsError:
                require(False, "Engineering ref lock belongs to another owner")
            try:
                actual = self.git_head()
                require(git(self.bare, "rev-parse", "--symbolic-full-name", REF) == REF,
                        "Engineering fixture requires a direct ref")
                with super()._change(expected) as (state, now):
                    require(not state.get("git_intent"), "Reconcile admitted Git publication first")
                    require((checkpoint_head or state["head"]) == actual, "Engineering ref moved")
                    yield state, now
                    require(state["head"] == actual, "Engineering ref moved")
            finally:
                lock.unlink()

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
        with self._publication(expected, op, token, head) as (state, attempt):
            parent = state["head"]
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
        with self._lock_owner(), super()._change(expected) as (state, _):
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


class WitnessedGitRecovery(GitRecovery):
    """Fail-closed variant with a separately provisioned disposable witness."""
    backend = "witnessed-disposable-git"

    def attach_witness(self, path, *, provision=False):
        path = Path(path).resolve()
        require(not path.is_relative_to(self.path.parent), "Witness shares recovery directory")
        if provision:
            state = self.read()
            require(state["backend"] == self.backend and state["revision"] == 0,
                    "Provision witness only at genesis")
            # Exclusive creation. An existing or damaged witness requires investigation.
            with path.open("xb"):
                pass
            with transaction(path) as db:
                db.execute("CREATE TABLE anchor (slot INTEGER PRIMARY KEY CHECK(slot=1), "
                           "revision INTEGER NOT NULL, digest TEXT NOT NULL, pending INTEGER NOT NULL)")
                db.execute("INSERT INTO anchor VALUES (1,0,?,0)", (self._digest(canonical(state)),))
        self.witness = path

    @staticmethod
    def _digest(raw):
        return hashlib.sha256(raw.encode()).hexdigest()

    def _begin_transition(self, revision, raw):
        require(hasattr(self, "witness"), "Witness required")
        with transaction(self.witness) as db:
            changed = db.execute("UPDATE anchor SET pending=1 WHERE slot=1 AND revision=? "
                                 "AND digest=? AND pending=0", (revision, self._digest(raw)))
            require(changed.rowcount == 1, "Witness mismatch or pending transition")

    def _seal_transition(self, revision, raw):
        with transaction(self.witness) as db:
            changed = db.execute("UPDATE anchor SET revision=?, digest=?, pending=0 "
                                 "WHERE slot=1 AND revision=? AND pending=1",
                                 (revision, self._digest(raw), revision - 1))
            require(changed.rowcount == 1, "Witness did not seal transition")
