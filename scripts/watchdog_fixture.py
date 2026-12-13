"""Disposable trust-boundary exercise. No network or production scheduler client."""
import hashlib
import hmac
import json
import secrets
import sqlite3
from contextlib import contextmanager, closing, ExitStack
from pathlib import Path

import watchdog_policy as policy

require = policy.require


def canonical(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"))


@contextmanager
def transaction(path):
    # mode=rw prevents disappearance of the trusted file from resetting history.
    with closing(sqlite3.connect(path.as_uri() + "?mode=rw", uri=True)) as db:
        with db:
            db.execute("BEGIN IMMEDIATE")
            yield db


class FakeScheduler:
    """Separate administrator-owned effect store. Drivers simulate starts and exits."""
    def __init__(self, path, secret):
        self.path = Path(path).resolve()
        self.secret = secret

    def open_store(self):
        return transaction(self.path)

    def accept(self, binding, now):
        with self.open_store() as db:
            db.execute("INSERT INTO requests VALUES (?,?)", ("schedule", binding["id"]))
            require(not self.revoked(db, binding["id"]), "Dispatch revoked")
            db.execute("INSERT INTO deliveries VALUES (?,?,?) ON CONFLICT(id) DO NOTHING",
                       (binding["id"], canonical(binding), now))
            require(self.lookup(db, binding["id"]) == binding, "Correlation key collision")

    @staticmethod
    def lookup(db, identifier):
        row = db.execute("SELECT binding FROM deliveries WHERE id=?", (identifier,)).fetchone()
        return json.loads(row[0]) if row else None

    @staticmethod
    def revoked(db, identifier):
        return db.execute("SELECT 1 FROM revoked WHERE id=?", (identifier,)).fetchone() is not None

    def revoke(self, identifier):
        with self.open_store() as db:
            db.execute("INSERT OR IGNORE INTO revoked VALUES (?)", (identifier,))

    def receipt(self, binding, run, start, status, at, seq):
        """Trusted fixture emitter. A retry cannot emit before scheduler acceptance."""
        data = dict(binding=binding, run=run, start=start, status=status, at=at, seq=seq)
        with self.open_store() as db:
            require(not self.revoked(db, binding["id"]), "Occurrence revoked")
            if binding.get("number", 0):
                require(self.lookup(db, binding["id"]) == binding and not self.revoked(db, binding["id"]),
                        "Unknown or revoked dispatch")
                accepted_at, = db.execute("SELECT accepted FROM deliveries WHERE id=?",
                                          (binding["id"],)).fetchone()
                require(start >= accepted_at, "Start precedes scheduler acceptance")
            previous = self.latest(db, binding["id"])
            if previous and previous != data:
                require(previous["run"] == run and previous["start"] == start and
                        previous["seq"] < seq and previous["at"] <= at and previous["status"] in {"running", "overdue", "unknown"},
                        "Stale or conflicting scheduler evidence")
            db.execute("INSERT OR REPLACE INTO observations VALUES (?,?)", (binding["id"], canonical(data)))
        return data, self.signature(data)

    @staticmethod
    def latest(db, identifier):
        row = db.execute("SELECT data FROM observations WHERE id=?", (identifier,)).fetchone()
        return json.loads(row[0]) if row else None

    def signature(self, data):
        return hmac.digest(self.secret, canonical(data).encode(), "sha256").hex()

    def alert(self, identifier, payload):
        with self.open_store() as db:
            db.execute("INSERT INTO requests VALUES (?,?)", ("alert", identifier))
            db.execute("INSERT OR IGNORE INTO alerts VALUES (?,?)", (identifier, canonical(payload)))


class Recovery:
    """Only this fixture service owns the checkpoint, recovery record and fake branch."""
    backend = "simulated"

    def __init__(self, path, scheduler, clock, reference_clock):
        self.path = Path(path).resolve()
        self.scheduler = scheduler
        self.reference_clock = reference_clock
        self.clock = clock  # trusted fixture clock, never a timestamp in a worker request

    @classmethod
    def create(cls, directory, scheduler_key, clock, head, reference_clock):
        path = Path(directory).resolve()
        path.mkdir(mode=0o700, exist_ok=False)
        scheduler = FakeScheduler(path / "scheduler.db", scheduler_key)
        with closing(sqlite3.connect(scheduler.path)) as db:
            db.executescript("CREATE TABLE deliveries(id TEXT PRIMARY KEY,binding TEXT NOT NULL,accepted INTEGER NOT NULL);"
                             "CREATE TABLE requests(kind TEXT,id TEXT);"
                             "CREATE TABLE observations(id TEXT PRIMARY KEY,data TEXT NOT NULL);"
                             "CREATE TABLE revoked(id TEXT PRIMARY KEY);"
                             "CREATE TABLE alerts(id TEXT PRIMARY KEY,payload TEXT NOT NULL);")
        service = cls(path / "service.db", scheduler, clock, reference_clock)
        with closing(sqlite3.connect(service.path)) as db, db:
            db.execute("CREATE TABLE recovery(revision INTEGER PRIMARY KEY, state TEXT NOT NULL)")
            db.execute("CREATE TRIGGER immutable_update BEFORE UPDATE ON recovery BEGIN "
                       "SELECT RAISE(ABORT,'immutable revision'); END")
            db.execute("CREATE TRIGGER immutable_delete BEFORE DELETE ON recovery BEGIN "
                       "SELECT RAISE(ABORT,'immutable revision'); END")
            state = dict(policy.initial(), head=head, heads=[head], checkpoint_seq=-1, evidence={}, outbox={}, checkpoints={})
            state["backend"] = cls.backend
            db.execute("INSERT INTO recovery VALUES (0,?)", (canonical(state),))
        return service

    @contextmanager
    def _begin_transition(self, revision, raw, *, scheduler_locked):
        yield

    def _seal_transition(self, revision, raw):
        pass

    def read(self):
        with transaction(self.path) as db:
            return json.loads(db.execute("SELECT state FROM recovery ORDER BY revision DESC LIMIT 1").fetchone()[0])

    @contextmanager
    def _change(self, expected, *, checkpoint_head=None, admit_publication=None, validate_settlement=None):
        with transaction(self.path) as db:
            old, raw = db.execute("SELECT revision,state FROM recovery ORDER BY revision DESC LIMIT 1").fetchone()
            require(old == expected, "Lost recovery CAS")
            state = json.loads(raw)
            require(state.get("backend", "simulated") == self.backend, "Wrong recovery backend")
            now = self.clock()
            require(type(now) is int and abs(now - self.reference_clock()) <= 5,
                    "Trusted clocks disagree")
            updated = policy.successor(state, expected, now)
            if admit_publication is not None:
                admit_publication(updated)
            with self._begin_transition(old, raw, scheduler_locked=admit_publication is not None):
                if validate_settlement is not None:
                    validate_settlement(updated)
            yield updated, now
            successor = canonical(updated)
            db.execute("INSERT INTO recovery VALUES (?,?)", (old + 1, successor))
        self._seal_transition(old + 1, successor)

    @staticmethod
    def original(task, run, start, head, action):
        return dict(id=policy.key(task, run, start, head, action), task=task, original_run=run,
                    original_start=start, head=head, action=action, number=0)

    def observe(self, expected, receipt):
        data, signature = receipt
        require(hmac.compare_digest(self.scheduler.signature(data), signature), "Invalid attestation")
        binding = data["binding"]
        op = policy.key(*(binding[k] for k in ("task", "original_run", "original_start", "head", "action")))
        with self._change(expected) as (s, now):
            require(type(data["seq"]) is int and 0 <= data["start"] <= data["at"] <= now,
                    "Invalid scheduler timestamp or sequence")
            with self.scheduler.open_store() as db:
                require(not self.scheduler.revoked(db, binding["id"]) and self.scheduler.latest(db, binding["id"]) == data, "Stale scheduler readback")
            row = s["operations"].get(op)
            attempts = row["attempts"] if row else []
            if attempts:
                attempt = attempts[-1]
                require(not attempt.get("revoked") and binding == attempt["binding"], "Wrong recovery attempt")
                if "run" not in attempt:
                    require(data["start"] >= attempt["intent_at"], "Start precedes intent")
                    # Authenticated delivery can reconcile a previously ambiguous intent.
                    require(row["phase"] == "intent" or row.get("reason") == "ambiguous scheduling intent",
                            "Unexpected late delivery")
                    if row["phase"] == "blocked":
                        row["ownership_floor"] = row["blocked_seq"]
                        row["episode"] = row.get("episode", 0) + 1
                    row["phase"] = "intent"
                    accepted = policy.acknowledge(s, s["revision"], now, op, fence=attempt["fence"],
                                                  run=data["run"], start=data["start"])
                    s["operations"] = accepted["operations"]
                else:
                    require((data["run"], data["start"]) == (attempt["run"], attempt["start"]),
                            "Wrong authenticated occurrence")
            else:
                require(binding == self.original(binding["task"], data["run"], data["start"],
                                                 binding["head"], binding["action"]), "Wrong original")
            last = s["evidence"].get(binding["id"])
            if last:
                require(data == last or (data["seq"] > last["seq"] and data["at"] >= last["at"]
                        and last["status"] in {"running", "overdue", "unknown"}), "Stale or conflicting observation")
            facts = s["checkpoints"].get(op, {})
            if facts.get("head") != s["head"]:
                facts = {}
            row = s["operations"].get(op, {})
            if facts.get("sequence", -1) <= row.get("ownership_floor", -2):
                facts = dict(facts, writer_clear=None)

            # A terminal attestation can settle an uncertain execution after a new control read.
            row = s["operations"].get(op)
            if (row and row["phase"] == "blocked" and row.get("reason") == "writer or delivery unresolved"
                    and data["status"] in {"failed", "completed"} and facts.get("writer_clear") is True
                    and facts.get("delivery_clear") is True and facts.get("head") == s["head"]
                    and facts.get("sequence", -1) > row["blocked_seq"]):
                row.update(phase="scheduled" if attempts else "observing", episode=row.get("episode", 0) + 1)
            result, _ = policy.observe(s, s["revision"], now,
                **{k: binding[k] for k in ("task", "original_run", "original_start", "head", "action")},
                current_head=s["head"], run=data["run"], start=data["start"], status=data["status"],
                **{k: facts.get(k) for k in ("backlog", "published", "writer_clear", "delivery_clear")})
            s["operations"] = result["operations"]
            if data["status"] == "running" and data != last:
                s["operations"][op]["ownership_floor"] = s["checkpoint_seq"]
            s["evidence"][binding["id"]] = data
            self._alert(s, op)
        return op

    def checkpoint(self, expected, head, op, *, sequence, backlog, published, writer_clear, delivery_clear):
        """Trusted fixture input from the simulated branch and ownership monitor."""
        require(isinstance(head, str) and len(head) == 40 and all(c in "0123456789abcdef" for c in head),
                "Missing exact branch head")
        with self._change(expected, checkpoint_head=head) as (s, _):
            require(type(sequence) is int and sequence > s["checkpoint_seq"], "Stale checkpoint readback")
            if head != s["head"]:
                require(head not in s["heads"], "Branch readback regressed")
                s["heads"].append(head)
            s["checkpoint_seq"] = sequence
            s["head"] = head
            s["checkpoints"][op] = dict(sequence=sequence, head=head, backlog=backlog, published=published,
                writer_clear=writer_clear, delivery_clear=delivery_clear)
            for owner, row in s["operations"].items():
                if row["phase"] == "intent" and row["head"] != head:
                    row.update(phase="blocked", reason="ambiguous scheduling intent", held=True)
                    self._alert(s, owner)

    @staticmethod
    def _eligible(s, op):
        row = s["operations"][op]
        facts = s["checkpoints"].get(op, {})
        require(not any(other["held"] for key, other in s["operations"].items() if key != op),
                "Another writer unresolved")
        require(all(cp.get("writer_clear") is True and cp.get("delivery_clear") is True
                    for cp in s["checkpoints"].values()), "Unresolved writer or delivery at checkpoint")
        require(facts.get("head") == s["head"] == row["head"] and facts.get("backlog") is True
                and facts.get("published") is False and facts.get("writer_clear") is True
                and facts.get("delivery_clear") is True, "Checkpoint is not eligible")

    def reserve(self, expected, op):
        token = secrets.token_hex(32)
        fence = hashlib.sha256(token.encode()).hexdigest()
        with self._change(expected) as (s, now):
            self._eligible(s, op)
            proposed = policy.reserve(s, s["revision"], now, op, current_head=s["head"],
                                      writer_clear=True, delivery_clear=True, fence=fence)
            s["operations"] = proposed["operations"]
            row = s["operations"][op]
            attempt = row["attempts"][-1]
            row["ownership_floor"] = s["checkpoint_seq"]
            attempt["binding"] = dict(self.original(*(row[k] for k in
                ("task", "original_run", "original_start", "head", "action"))), id=fence,
                number=attempt["number"], checkpoint=expected, fence=fence)
        return token

    def dispatch(self, expected, op, *, lose_ack=False):
        with self._change(expected) as (s, now):
            self._eligible(s, op)
            row = s["operations"][op]
            require(row["phase"] == "intent" and row["held"], "No pending dispatch")
            binding = row["attempts"][-1]["binding"]
            # Reconcile first even if the caller crashed before committing local acceptance.
            try:
                with self.scheduler.open_store() as db:
                    accepted = self.scheduler.lookup(db, binding["id"])
                if accepted is None:
                    self.scheduler.accept(binding, now)
                else:
                    require(accepted == binding, "Unmatched scheduler acceptance")
            except (sqlite3.Error, policy.RecoveryError):
                row.update(phase="blocked", reason="ambiguous scheduling intent", held=True)
                self._alert(s, op)
                return
            if lose_ack:
                raise TimeoutError("Injected loss after scheduler acceptance")
            row["attempts"][-1]["accepted"] = True

    def uncertain(self, expected, op):
        with self._change(expected) as (s, _):
            row = s["operations"][op]
            require(row["phase"] == "intent", "No unresolved intent")
            row.update(phase="blocked", reason="ambiguous scheduling intent", held=True)
            self._alert(s, op)

    @staticmethod
    def _alert(s, op):
        row = s["operations"][op]
        if row["phase"] == "blocked":
            identifier = f'{op}/{row.get("episode", 0)}'
            if identifier not in s["outbox"]:
                row["blocked_seq"] = s["checkpoint_seq"]
            s["outbox"].setdefault(identifier, dict(op=op, head=row["head"], reason=row["reason"],
                run=row["attempts"][-1].get("run") if row["attempts"] else row["original_run"],
                original_run=row["original_run"], attempts=len(row["attempts"]), delivered=False))

    def deliver_alert(self, expected, identifier, *, lose_ack=False):
        with self._change(expected) as (s, _):
            item = s["outbox"][identifier]
            if not item["delivered"]:
                with self.scheduler.open_store() as db:
                    receipt = db.execute("SELECT payload FROM alerts WHERE id=?", (identifier,)).fetchone()
                if receipt is None:
                    self.scheduler.alert(identifier, item)
                else:
                    require(receipt[0] == canonical(item), "Conflicting alert receipt")
                if lose_ack:
                    raise TimeoutError("Injected loss after alert delivery")
                item["delivered"] = True

    def publish(self, expected, op, token, head):
        """One simulated engineering write, atomic with verifying and consuming authority."""
        require(isinstance(head, str) and len(head) == 40 and all(c in "0123456789abcdef" for c in head),
                "Invalid successor")
        with self._publication(expected, op, token, head) as (s, attempt):
            attempt["published"] = head
            s["heads"].append(head)
            s["head"] = head

    @contextmanager
    def _publication(self, expected, op, token, head):
        # Acquire recovery then scheduler, as in dispatch. Keep the scheduler
        # write barrier through recovery COMMIT, including the Git intent.
        with ExitStack() as barrier:
            def admit(state):
                db = barrier.enter_context(self.scheduler.open_store())
                self._admit_publication(db, state, op, token, head)

            with self._change(expected, admit_publication=admit) as (state, _):
                yield state, state["operations"][op]["attempts"][-1]

    def _admit_publication(self, db, s, op, token, head):
        row = s["operations"][op]
        self._eligible(s, op)
        attempt = row["attempts"][-1]
        latest = self.scheduler.latest(db, attempt["binding"]["id"])
        require(latest and latest["status"] == "running" and latest == s["evidence"].get(attempt["fence"])
                and not self.scheduler.revoked(db, attempt["fence"]), "Writer is no longer running")
        require(row["action"] == "engineering" and row["phase"] == "scheduled" and row["held"]
                and not attempt.get("published") and head not in s["heads"]
                and hmac.compare_digest(row["attempts"][-1]["fence"],
                                        hashlib.sha256(token.encode()).hexdigest()),
                "Writer lacks current fence")

    def reconcile(self, expected, op):
        """Trusted coordinator intervention. Revoke old authority before clearing the slot."""
        with self._change(expected) as (s, now):
            row = s["operations"][op]
            facts = s["checkpoints"][op]
            require(row["phase"] == "blocked" and facts["head"] == s["head"] and facts["writer_clear"] is True
                    and facts["sequence"] > row["blocked_seq"]
                    and facts["delivery_clear"] is True and type(facts["backlog"]) is bool
                    and type(facts["published"]) is bool, "Reconciliation evidence missing")
            if row["attempts"]:
                attempt = row["attempts"][-1]
                self.scheduler.revoke(attempt["binding"]["id"])
                attempt["revoked"] = True
            else:
                self.scheduler.revoke(op)
            row.update(held=False)
            if row["head"] != s["head"]:
                row["phase"] = "superseded"
            elif facts["published"] or not facts["backlog"]:
                row["phase"] = "done"
            elif len(row["attempts"]) < policy.MAX_RETRIES:
                row.update(phase="waiting", episode=row.get("episode", 0) + 1,
                           next_retry=max(row.get("next_retry", 0),
                                          now + policy.HOUR * 2**len(row["attempts"])))
