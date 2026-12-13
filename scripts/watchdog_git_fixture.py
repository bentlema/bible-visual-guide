"""Engineering-only fixture. The private service directory owns a disposable bare ref."""
import os
import hashlib
import re
import fcntl
from contextlib import contextmanager
from pathlib import Path

from fixture_git import REF, git
from watchdog_fixture import FakeScheduler, Recovery, canonical, require, transaction


# The transport endpoint grants clients no ref movement, even across service death.
REF_HOOK = """#!/bin/sh
[ "$1" = prepared ] || exit 0
while read -r old new ref; do
    [ "$old" = "$new" ] || exit 1
done
"""


def _settle_ref(bare, parent, child):
    """Private local administrator command, called after durable admission."""
    git(bare, "-c", "core.hooksPath=/dev/null", "update-ref", REF, child, parent)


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
    def _change(self, expected, *, checkpoint_head=None, admit_publication=None):
        with self._lock_owner() as (marker, lock):
            try:
                os.link(marker, lock)
            except FileExistsError:
                require(False, "Engineering ref lock belongs to another owner")
            try:
                actual = self.git_head()
                require(git(self.bare, "rev-parse", "--symbolic-full-name", REF) == REF,
                        "Engineering fixture requires a direct ref")
                with super()._change(expected, admit_publication=admit_publication) as (state, now):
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

    def _admit_publication(self, db, state, op, token, head):
        super()._admit_publication(db, state, op, token, head)
        require(not state.get("git_intent"), "Reconcile admitted Git publication first")
        parent = state["head"]
        require(git(self.bare, "rev-list", "--parents", "-1", head) == f"{head} {parent}",
                "Candidate must be an exact direct child")
        require(git(self.bare, "diff-tree", "--no-commit-id", "--name-only", "-r", parent, head)
                == "engineering.txt" and git(self.bare, "ls-tree", head, "engineering.txt")
                .startswith("100644 blob "), "Candidate exceeds disposable engineering scope")

    def publish(self, expected, op, token, head):
        """Commit admission before settlement. Only finish() can clear the intent."""
        require(isinstance(head, str) and re.fullmatch("[0-9a-f]{40}", head), "Invalid Git candidate")
        with self._publication(expected, op, token, head) as (state, attempt):
            state["git_intent"] = dict(parent=state["head"], child=head, operation=op,
                                       fence=attempt["fence"], revision=expected + 1)
        self.finish(expected + 1)

    def finish(self, expected):
        def validate(state):
            intent = state.get("git_intent")
            require(intent and intent["revision"] == expected, "No matching Git intent")
            attempt = state["operations"][intent["operation"]]["attempts"][-1]
            require(attempt["fence"] == intent["fence"] and state["head"] == intent["parent"], "Intent mismatch")

        with self._lock_owner(), super()._change(expected, validate_settlement=validate) as (state, _):
            intent = state["git_intent"]
            parent, child = intent["parent"], intent["child"]
            attempt = state["operations"][intent["operation"]]["attempts"][-1]
            actual = self.git_head()
            require(actual in (parent, child), "Divergent Git ref: reconciliation required")
            if actual == parent:
                _settle_ref(self.bare, parent, child)
            require(self.git_head() == child, "Publication acknowledgement uncertain")
            attempt["published"] = child
            state["head"] = child
            state["heads"].append(child)
            del state["git_intent"]


class WitnessedScheduler(FakeScheduler):
    """Seal scheduler effects and external revocations in the same SQLite commit."""

    def __init__(self, scheduler, witness):
        super().__init__(scheduler.path, scheduler.secret)
        self.witness = witness

    @staticmethod
    def fingerprint(db):
        tables = ("requests", "deliveries", "observations", "revoked", "alerts")
        rows = [db.execute(f"SELECT * FROM {name} ORDER BY rowid").fetchall() for name in tables]
        return hashlib.sha256(canonical(rows).encode()).hexdigest()

    @contextmanager
    def open_store(self):
        require(self.witness.samefile(self.witness.with_suffix(".pin")), "Scheduler witness identity changed")
        with transaction(self.path) as db:
            # Both durable files use SQLite rollback journals on one local filesystem.
            db.execute("ATTACH DATABASE ? AS retained", (self.witness.as_uri() + "?mode=rw",))
            for schema in ("main", "retained"):
                require(db.execute(f"PRAGMA {schema}.journal_mode").fetchone() == ("delete",),
                        "Require rollback journals")
            before = self.fingerprint(db)
            sealed = db.execute("SELECT digest FROM retained.scheduler_anchor WHERE slot=1").fetchone()
            require(sealed == (before,), "Scheduler restore requires reconciliation")
            yield db
            after = self.fingerprint(db)
            if before != after:
                db.execute("UPDATE retained.scheduler_anchor SET digest=? WHERE slot=1", (after,))


class WitnessedGitRecovery(GitRecovery):
    """Fail-closed variant with a separately provisioned disposable witness."""
    backend = "witnessed-disposable-git"

    def attach_witness(self, path, *, provision=False):
        # The fixture administrator owns this sibling directory independently of
        # both restorable stores. Recovery callers cannot select another anchor.
        authority = self.path.parent.with_name(self.path.parent.name + ".authority")
        fixed = authority / "witness.db"
        require(Path(path).absolute() == fixed and not authority.is_symlink() and not fixed.is_symlink(),
                "Unexpected witness identity")
        path = fixed
        if provision:
            state = self.read()
            require(state["backend"] == self.backend and state["revision"] == 0,
                    "Provision witness only at genesis")
            # Exclusive creation. An existing or damaged witness requires investigation.
            authority.mkdir(mode=0o700, exist_ok=False)
            with path.open("xb"):
                pass
            with transaction(path) as db:
                db.execute("CREATE TABLE anchor (slot INTEGER PRIMARY KEY CHECK(slot=1), "
                           "revision INTEGER NOT NULL, digest TEXT NOT NULL, pending INTEGER NOT NULL)")
                db.execute("INSERT INTO anchor VALUES (1,0,?,0)", (self._digest(canonical(state)),))
            os.link(path, path.with_suffix(".pin"))
            scheduler_anchor = authority / "scheduler.db"
            with scheduler_anchor.open("xb"):
                pass
            with transaction(scheduler_anchor) as db, transaction(self.scheduler.path) as scheduler_db:
                digest = WitnessedScheduler.fingerprint(scheduler_db)
                db.execute("CREATE TABLE scheduler_anchor (slot INTEGER PRIMARY KEY CHECK(slot=1), digest TEXT NOT NULL)")
                db.execute("INSERT INTO scheduler_anchor VALUES (1,?)", (digest,))
            os.link(scheduler_anchor, scheduler_anchor.with_suffix(".pin"))
        self.witness = path
        self._verify_witness()
        require(self.scheduler.path == self.path.parent / "scheduler.db", "Unexpected scheduler store")
        self.scheduler = WitnessedScheduler(self.scheduler, authority / "scheduler.db")

    def _verify_witness(self):
        require(hasattr(self, "witness") and self.witness.is_file()
                and self.witness.samefile(self.witness.with_suffix(".pin")), "Witness identity changed")

    @staticmethod
    def _digest(raw):
        return hashlib.sha256(raw.encode()).hexdigest()

    @contextmanager
    def _begin_transition(self, revision, raw, *, scheduler_locked):
        self._verify_witness()
        with transaction(self.witness) as db:
            seal = db.execute("SELECT revision,digest,pending FROM anchor WHERE slot=1").fetchone()
            require(seal == (revision, self._digest(raw), 0), "Witness mismatch or pending transition")
            yield  # Validate settlement while the recovery and witness rows are locked.
            db.execute("UPDATE anchor SET pending=1 WHERE slot=1")
        if not scheduler_locked:
            with self.scheduler.open_store():
                pass  # Publication already holds a corroborated scheduler transaction.

    def _seal_transition(self, revision, raw):
        self._verify_witness()
        with transaction(self.witness) as db:
            changed = db.execute("UPDATE anchor SET revision=?, digest=?, pending=0 "
                                 "WHERE slot=1 AND revision=? AND pending=1",
                                 (revision, self._digest(raw), revision - 1))
            require(changed.rowcount == 1, "Witness did not seal transition")
