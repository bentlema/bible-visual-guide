"""Qualification controller for an uninterrupted foreground pair. No production entry point."""
from copy import deepcopy
from threading import Lock

from jacob_trial import publish, push_ci
from portrait_sibling_guard import ledger, verify_sibling_history, verify_transition


class CheckedPublication:
    """One coordinator owns the clean checkout, authenticated exchange and journal."""
    def __init__(self, queue, exchange):
        self.queue = queue
        self.exchange = exchange
        self._journal = {}

    def commit(self, parent, person, row, paths, message):
        def check(base, draft):
            verify_transition(self.queue.root, base, draft, person, row)

        head = publish(self.queue, parent, paths, message, self.exchange, validate_draft=check)
        actual = ledger(self.queue.root, head)["assignments"][person]
        if actual != row:
            raise ValueError("Published portrait row differs from intended transition")
        push_ci(self.queue, head, self.exchange)
        self._journal[head] = (person, deepcopy(actual))
        return head

    def verify_return(self, charge, live, person, row, siblings):
        verify_sibling_history(self.queue.root, charge, live, person, row, siblings, self._journal)


class PairController:
    """Serialize charge, CI and submission. A native submission must return an observable future."""
    def __init__(self, groups, claims, operations, suspend=None):
        if set(groups) != set(claims) or len(claims) != 2 or len(set(map(id, claims.values()))) != 2:
            raise ValueError("Expected two independent claimants")
        self.groups = {slot: tuple(group) for slot, group in groups.items()}
        people = [person for group in self.groups.values() for person in group]
        if any(len(group) != 5 for group in self.groups.values()) or len(set(people)) != 10:
            raise ValueError("Expected disjoint five-person lists")
        self.claims = dict(claims)
        self.operations = operations
        self.pending = {}
        self.staged = {}
        self.next_index = dict.fromkeys(groups, 0)
        self.suspend = suspend
        self.halted = False
        self._lock = Lock()

    def _stage(self, slot):
        person, _, row, future = self.pending[slot]
        reply = future.result()
        self.operations.validate_return(reply)
        if reply["dispatch"] != row["dispatch"]:
            raise ValueError("Return belongs to another dispatch")
        if slot not in self.staged:
            path = self.claims[slot].stage(person, reply["original_bytes"], reply["sha256"])
            self.staged[slot] = (path, reply["sha256"])
        path, digest = self.staged[slot]
        if digest != reply["sha256"]:
            raise ValueError("Staged return changed")
        return path, reply

    def _check_pending(self):
        for slot, (_, _, _, future) in self.pending.items():
            if future.done():
                self._stage(slot)

    def dispatch(self, slot):
        with self._lock:
            if self.halted or slot in self.pending:
                raise ValueError("Dispatch suspended or slot occupied")
            person = self.groups[slot][self.next_index[slot]]
            try:
                # Detect an already completed ambiguous return before admitting another.
                self._check_pending()
                evidence = self.operations.preflight(slot, person)
                charge, row = self.operations.charge(slot, person, evidence)
                self.operations.preflight_after_charge(slot, person, evidence, charge, row)
                self._check_pending()
                future = self.operations.submit_once(slot, person, charge, row)
                self.pending[slot] = (person, charge, deepcopy(row), future)
            except BaseException:
                self.halted = True
                if self.suspend is not None:
                    self.suspend()
                raise

    def settle(self, slot):
        with self._lock:
            person, charge, row, future = self.pending[slot]
            if not future.done():
                raise ValueError("Return still pending")
            try:
                path, reply = self._stage(slot)
                siblings = set().union(*(group for other, group in self.groups.items() if other != slot))
                self.operations.save_return(person, charge, row, siblings, path, reply)
                self.claims[slot].acknowledge(person, reply["sha256"])
                del self.pending[slot]
                del self.staged[slot]
                self.next_index[slot] += 1
            except BaseException:
                self.halted = True
                if self.suspend is not None:
                    self.suspend()
                raise


class ForegroundOperations:
    """Caller supplies reviewed per-slot evidence and an uninterrupted native submission adapter."""
    def __init__(self, queue, publisher, admission, observe, submit):
        self.queue = queue
        self.publisher = publisher
        self.admission = deepcopy(admission)
        self.observe = observe
        self.submit = submit

    def preflight(self, slot, person):
        from bilhah_foreground import check_capacity
        from jacob_trial import fresh
        from portrait_queue import q

        with self.queue.transition() as (ledger_data, people, base):
            source, capability, holds = self.observe(slot, person)
            fresh(self.queue, source)
            if source != self.admission or holds != source["holds"] or person not in source["groups"][slot]:
                raise ValueError("Trial evidence or slot binding changed")
            entry = people[person]
            q.text_only_preflight(self.queue.root, entry["prompt"]["path"], capability)
            cap = q.strict_json(capability)
            permit = dict(source, provider_remaining_calls=cap["provider_remaining_calls"])
            baseline = source["provider_remaining_calls"]
            used = sum(row.get("session") == source["session"] and row.get("execution_kind") == "two-worker-trial"
                       for row in ledger_data["assignments"].values())
            if type(baseline) is int and (type(cap["provider_remaining_calls"]) is not int
                                          or cap["provider_remaining_calls"] > baseline - used):
                raise ValueError("Reported capacity exceeds reviewed baseline")
            check_capacity(self.queue, permit, cap, ledger_data["assignments"])
            return base, deepcopy(entry), deepcopy(cap)

    def charge(self, slot, person, evidence):
        import secrets
        from portrait_queue import LEDGER

        expected, entry, _ = evidence
        with self.queue.transition() as (ledger_data, people, base):
            rows = ledger_data["assignments"]
            if base != expected or people[person] != entry or person in rows:
                raise ValueError("Head, candidate or assignment changed")
            row = dict(id=secrets.token_hex(16), attempt=secrets.token_hex(16),
                       dispatch=secrets.token_hex(16), worker=slot, state="dispatched",
                       session=self.admission["session"], assigned_from=base,
                       authorized_at=self.queue.now(), execution_kind="two-worker-trial",
                       parameters=deepcopy(evidence[2]["parameters"]),
                       admission=self.admission["source_pin"], prompt=entry["prompt"],
                       profile=entry["profile"], profile_record_sha256=entry["profile_record_sha256"])
            rows[person] = row
            self.queue.save(ledger_data)
            head = self.publisher.commit(base, person, row, [LEDGER], "Charge first attempt for " + person)
        return head, row

    def preflight_after_charge(self, slot, person, evidence, charge, row):
        # The slot charge already counts towards daily limits. Recheck observed status and pins.
        from jacob_trial import fresh
        from portrait_queue import q

        with self.queue.transition() as (current, people, base):
            source, capability, holds = self.observe(slot, person)
            fresh(self.queue, source)
            q.text_only_preflight(self.queue.root, people[person]["prompt"]["path"], capability)
            if (base != charge or current["assignments"][person] != row or source != self.admission
                    or holds != source["holds"] or people[person] != evidence[1]
                    or q.strict_json(capability) != evidence[2]):
                raise ValueError("Charge, capacity, prompt or controls changed")

    def submit_once(self, slot, person, charge, row):
        return self.submit(slot, person, charge, deepcopy(row))

    @staticmethod
    def validate_return(reply):
        import hashlib
        if (reply["outcome"] != "original-returned" or not reply["origin_url"].startswith("https://")
                or type(reply["original_bytes"]) is not bytes or not reply["original_bytes"]
                or len(reply["original_bytes"]) != reply["bytes"]
                or hashlib.sha256(reply["original_bytes"]).hexdigest() != reply["sha256"]):
            raise ValueError("Uncertain return")

    def save_return(self, person, charge, row, siblings, path, reply):
        from jacob_trial import preserve
        from portrait_queue import LEDGER

        with self.queue.transition() as (current, _, base):
            self.publisher.verify_return(charge, base, person, row, siblings)
            saved = current["assignments"][person]
            saved["dispatch_head"] = charge
            paths = preserve(self.queue, path, person, saved, row["parameters"], reply)
            self.queue.save(current)
            self.publisher.commit(base, person, saved, [LEDGER, *paths], "Save original for " + person)


def open_reviewed_pair(queue, exchange, trusted_review_pin, controls, capability, root, receivers, challenges):
    """Open once on a fresh private shared host. Receiver IDs are authenticated by the operator."""
    from pathlib import Path
    from portrait_batch_claimants import BatchClaimants
    from portrait_pair_admission import bind_receiver, check_controls, read_admission
    from portrait_pair_transport import consume_attestation, submit, suspend
    from portrait_queue import REPO, q

    root = Path(root).resolve()
    q.require(not root.is_relative_to(queue.root), "Expected independent private staging")
    source = read_admission(queue, trusted_review_pin, controls())
    groups = {slot: record["people"] for slot, record in source["slots"].items()}
    q.require(set(receivers) == set(groups), "Incomplete receiving pair")
    for slot, (execution, key) in receivers.items():
        bind_receiver(source, slot, execution, key)
        consume_attestation(Path(challenges) / slot, key, slot, execution, source["session"])
    root.mkdir(mode=0o700, exist_ok=False)
    broker = BatchClaimants(root / "claims", groups)
    claims = {slot: broker.claim(slot, broker.issue(slot)) for slot in groups}
    for slot in groups:
        (root / slot).mkdir(mode=0o700)

    def observe(slot, person):
        live = controls()
        check_controls(queue, source, live)
        return source, capability(slot, person), live["holds"]

    def dispatch(slot, person, charge, row):
        live = controls()
        check_controls(queue, source, live)
        q.require(queue.publication(queue.root, REPO) == charge, "Charge changed before submission")
        q.require(not (root / "halted").exists(), "Dispatch halted")
        return submit(root / slot, receivers[slot][1], slot, person, charge, row, source["expires_at"])

    operations = ForegroundOperations(queue, CheckedPublication(queue, exchange), source, observe, dispatch)
    return PairController(groups, claims, operations, suspend=lambda: suspend(root))
