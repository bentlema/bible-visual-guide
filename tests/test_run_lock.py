"""Exercise Coordinator lock proposals with synthetic, read-only scheduler evidence."""
import copy
import hashlib
from pathlib import Path
import sys
import unittest
import uuid

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from run_lock import propose


TREE = "31d775942546ff230307513f5f0cb33546018d99"
TASK = "6b19dc5206308190830b9d8105f9201a"


def run(hour):
    # The actual start precedes the named slot. Never infer overlap from the slot.
    return dict(id=str(uuid.uuid4()), recorded_status="in_progress",
                scheduled_for=f"2026-12-27T{hour+1:02}:18:26Z",
                started_at=f"2026-12-27T{hour:02}:54:44Z", completed_at=None)


def proof(bundle):
    return dict(guide=bundle["guide"], publisher=bundle["publisher"],
                unresolved=[], active_jobs=[], divergent_stages=[],
                history_complete=True, checkpoints_verified=True)


def snapshot(bundle, action):
    """The caller may advance its owned SHA only after successful CAS and readback."""
    proposal = propose(copy.deepcopy(bundle), action)
    if (proposal["parent_sha"] != bundle["commit"]["sha"] or
            proposal["tree_sha"] != TREE):
        raise AssertionError("Proposal must preserve the exact head and tree")
    digest = hashlib.sha256((proposal["parent_sha"] + proposal["message"]).encode()).hexdigest()
    return dict(sha=digest[:40], parents=[dict(sha=proposal["parent_sha"])],
                message=proposal["message"], tree=dict(sha=TREE))


class RunLockTests(unittest.TestCase):
    def setUp(self):
        current = run(14)
        self.bundle = dict(
            commit=dict(sha="a"*40, parents=[dict(sha="b"*40)],
                        message="000003 release " + str(uuid.uuid4()), tree=dict(sha=TREE)),
            task=dict(id=TASK, is_enabled=True, run_details=dict(run_history=dict(runs=[current]))),
            run_id=current["id"], token=str(uuid.uuid4()), guide="c"*40, publisher="d"*40,
            now="2026-12-27T14:55:00Z", phase="preflight", transaction="preflight",
        )

    def move(self, action, **fields):
        self.bundle.update(fields)
        self.bundle["commit"] = snapshot(self.bundle, action)
        self.bundle["owned_sha"] = self.bundle["commit"]["sha"]

    def reject(self, action, **fields):
        with self.assertRaises((ValueError, KeyError)):
            propose(dict(copy.deepcopy(self.bundle), **fields), action)

    def successor(self, status="completed"):
        old, = self.bundle["task"]["run_details"]["run_history"]["runs"]
        old.update(recorded_status=status, completed_at="2026-12-27T15:04:50Z")
        current = run(15)
        self.bundle["task"]["run_details"]["run_history"]["runs"] = [current, old]
        self.bundle.update(run_id=current["id"], token=str(uuid.uuid4()),
                           now="2026-12-27T15:55:00Z", phase="preflight", transaction="preflight")
        self.bundle.pop("owned_sha")
        self.bundle["proof"] = proof(self.bundle)

    def test_scheduler_uuid_is_not_the_private_token(self):
        run_id = "ae1e28da-6356-8012-adc3-942573ce3321"
        self.bundle["task"]["run_details"]["run_history"]["runs"][0]["id"] = run_id
        self.reject("acquire", run_id=run_id, token=run_id)
        self.move("acquire", run_id=run_id)
        self.reject("release", guide="e"*40)
        self.move("release")

    def test_normal_lifecycle_and_release(self):
        self.move("acquire")
        self.reject("idle", proof=proof(self.bundle))
        self.reject("heartbeat")
        self.move("begin", phase="slot", transaction="preview", now="2026-12-27T14:56:00Z")
        self.reject("release")
        self.reject("begin")
        previous = self.bundle["owned_sha"]
        self.move("heartbeat", now="2026-12-27T14:57:00Z")
        self.reject("heartbeat", owned_sha=previous)
        self.bundle.update(guide="e"*40, publisher="f"*40)
        self.move("idle", proof=proof(self.bundle), now="2026-12-27T15:01:00Z")
        self.move("release", phase="closeout", transaction="closeout", now="2026-12-27T15:02:00Z")
        self.successor()
        self.move("acquire")

    def test_wrong_snapshot_or_scheduler(self):
        commit = self.bundle["commit"]
        self.reject("acquire", commit=dict(commit, tree=dict(sha="0"*40)))
        self.reject("acquire", commit=dict(commit, parents=[]))
        self.reject("acquire", task=dict(self.bundle["task"], id="f"*32))
        self.reject("acquire", run_id=str(uuid.uuid4()))
        self.reject("acquire", token="not-a-uuid")
        self.reject("acquire", commit=dict(commit, message="000003 acquire " + str(uuid.uuid4())))
        self.bundle["task"]["run_details"]["run_history"]["runs"].append(run(13))
        self.reject("acquire")

    def test_fence_every_owner_transition(self):
        self.move("acquire")
        self.bundle.update(phase="pair", transaction="first-pair", now="2026-12-27T14:56:00Z")
        self.bundle.pop("owned_sha")
        self.reject("begin")
        self.bundle["owned_sha"] = self.bundle["commit"]["sha"]
        for action in ("release", "begin", "heartbeat", "idle"):
            with self.subTest(action=action):
                self.reject(action, owned_sha="0"*40, proof=proof(self.bundle))
                self.reject(action, token=str(uuid.uuid4()), proof=proof(self.bundle))
                self.reject(action, run_id=str(uuid.uuid4()), proof=proof(self.bundle))
            if action == "begin":
                self.move(action)

    def test_clock_and_budget_use_the_actual_start(self):
        self.reject("acquire", now="2026-12-27T14:54:43Z")
        self.reject("acquire", now="2026-12-27T15:18:44Z")
        self.move("acquire")
        self.bundle.update(phase="pair", transaction="first-pair")
        self.reject("begin", now="2026-12-27T14:54:58Z")
        # Three minutes of closeout within 25 for pairs or 27 for sheets.
        self.reject("begin", now="2026-12-27T15:16:44Z")
        self.reject("begin", phase="slot", now="2026-12-27T15:18:44Z")
        self.move("begin", phase="slot", transaction="key", now="2026-12-27T14:56:00Z")
        self.reject("heartbeat", now="2026-12-27T14:55:59Z")
        self.reject("heartbeat", phase="read")
        self.reject("heartbeat", transaction="different-key")
        self.reject("idle", transaction="different-key", proof=proof(self.bundle))

    def test_cannot_start_on_changed_heads_or_modified_snapshot(self):
        self.move("acquire")
        self.bundle.update(phase="slot", transaction="key")
        self.reject("begin", guide="f"*40)
        self.reject("begin", publisher="e"*40)
        commit = self.bundle["commit"]
        self.reject("begin", commit=dict(commit, parents=[dict(sha="0"*40)]))
        self.reject("begin", commit=dict(commit, message=commit["message"] + " "))

    def test_recover_idle_without_exposing_an_unlocked_head(self):
        self.move("acquire")
        old_token = self.bundle["token"]
        head = self.bundle["commit"]["sha"]
        self.successor("failed")
        self.reject("acquire")
        self.reject("recover", token=old_token)
        self.move("recover")
        self.assertEqual(self.bundle["commit"]["parents"], [dict(sha=head)])
        self.reject("release", token=old_token)
        self.bundle.update(phase="metadata", transaction="handoff", now="2026-12-27T15:56:00Z")
        self.reject("begin", owned_sha=head)
        self.move("begin")

    def test_recover_verified_boundary_after_completed_run(self):
        self.move("acquire")
        self.move("begin", phase="metadata", transaction="handoff", now="2026-12-27T14:56:00Z")
        self.bundle["guide"] = "e"*40
        self.move("idle", proof=proof(self.bundle), now="2026-12-27T15:01:00Z")
        self.successor()
        self.move("recover")

    def test_busy_cannot_be_reclaimed_by_age_or_terminal_status(self):
        self.move("acquire")
        self.move("begin", phase="read", transaction="batch-read", now="2026-12-27T14:56:00Z")
        self.successor("failed")
        self.reject("recover")

    def test_recovery_needs_unambiguous_terminal_evidence(self):
        self.move("acquire")
        self.successor()
        current, old = self.bundle["task"]["run_details"]["run_history"]["runs"]
        for records in ([current], [current, old, old], [current, old, run(13)],
                        [current, dict(old, recorded_status="in_progress", completed_at=None)],
                        [current, dict(old, recorded_status="no_update")],
                        [current, dict(old, completed_at=None)],
                        [current, dict(old, started_at="2026-12-27T14:54:45Z")],
                        [current, dict(old, completed_at="2026-12-27T14:54:51Z")],
                        [current, dict(old, completed_at=current["started_at"])],
                        [current, dict(old, completed_at="2026-12-27T15:54:48Z")]):
            self.bundle["task"]["run_details"]["run_history"]["runs"] = records
            self.reject("recover")

    def test_recovery_rejects_drift_even_with_fresh_proof(self):
        self.move("acquire")
        self.successor()
        for key in ("guide", "publisher"):
            changed = dict(self.bundle, **{key: "e"*40})
            self.reject("recover", **{key: "e"*40}, proof=proof(changed))

    def test_reject_unknown_or_outstanding_work_at_both_boundaries(self):
        self.move("acquire")
        idle = copy.deepcopy(self.bundle)
        self.move("begin", phase="slot", transaction="comparison", now="2026-12-27T14:56:00Z")
        for action in ("idle", "recover"):
            if action == "recover":
                self.bundle = idle
                self.successor()
            valid = proof(self.bundle)
            self.bundle.pop("proof", None)
            self.reject(action)
            for key, value in (("guide", "1"*40), ("publisher", "2"*40),
                               ("unresolved", ["request"]), ("active_jobs", ["verifier"]),
                               ("divergent_stages", ["stage"]), ("history_complete", False),
                               ("checkpoints_verified", False)):
                with self.subTest(action=action, key=key):
                    self.reject(action, proof=dict(valid, **{key: value}))
                    self.reject(action, proof={k: v for k, v in valid.items() if k != key})

    def advance_with_history(self, action, **kwargs):
        old = copy.deepcopy(self.bundle["commit"])
        self.move(action, **kwargs)
        record = self.bundle["commit"]
        if action == "acquire":
            record["committed_at"] = "2026-12-27T14:55:01Z"
            record["lineage"] = []
            record["boundary"] = old
        else:
            lineage = old.pop("lineage")
            record["boundary"] = old.pop("boundary")
            record["lineage"] = [old, *lineage]

    def changed_start(self):
        self.advance_with_history("acquire")
        self.advance_with_history("begin", phase="metadata", transaction="joshua-handoff",
                                  now="2026-12-27T15:16:01Z")
        r, = self.bundle["task"]["run_details"]["run_history"]["runs"]
        r["started_at"] = "2026-12-27T15:18:40.104533Z"
        self.bundle.update(now="2026-12-27T15:18:41Z", guide="e"*40)
        self.bundle["proof"] = proof(self.bundle)
        return r

    def test_later_observation_latches_closeout_and_preserves_original_budget(self):
        from run_lock import decode
        row = self.changed_start()
        original = decode(self.bundle["commit"])
        for action in ("heartbeat", "begin", "recover", "acquire", "release", "check"):
            self.reject(action)
        self.reject("idle", token=str(uuid.uuid4()))
        self.reject("idle", owned_sha="0"*40)
        self.reject("idle", proof=dict(proof(self.bundle), unresolved=["ticket"]))
        self.advance_with_history("idle")
        self.assertTrue(decode(self.bundle["commit"])["closing"])
        # Even a later reversion of the scheduler field cannot reopen this owner.
        changed = row["started_at"]
        row["started_at"] = original["started"]
        self.reject("begin", now="2026-12-27T15:18:42Z")
        row["started_at"] = changed
        self.advance_with_history("release", now="2026-12-27T15:18:45Z")
        final = decode(self.bundle["commit"])
        for k in ("run", "token", "started", "deadline", "slot"):
            self.assertEqual(original[k], final[k])
        self.assertEqual(final["state"], "released")
        self.assertEqual(final["deadline"], "2026-12-27T15:21:44+00:00")

    def test_drift_requires_single_slot_and_complete_exact_chain(self):
        from run_lock import decode, encode
        r = self.changed_start()
        c = self.bundle["commit"]
        self.reject("idle", commit=dict(c, lineage=[]))
        self.reject("idle", commit=dict(c, boundary=dict(c["boundary"], sha="f"*40)))
        first, = c["lineage"]
        for change in (dict(sha="0"*40), dict(committed_at="2026-12-27T15:19:01Z"),
                       dict(tree=dict(sha="3"*40)), dict(parents=[])):
            self.reject("idle", commit=dict(c, lineage=[dict(first, **change)]))
        for change in (dict(token=str(uuid.uuid4())), dict(run=str(uuid.uuid4())),
                       dict(slot="2026-12-27T15:18:27+00:00"), dict(phase="pair"),
                       dict(guide="1"*40), dict(closing=True)):
            bad = dict(first, message=encode(dict(decode(first), **change)))
            self.reject("idle", commit=dict(c, lineage=[bad]))
        runs = self.bundle["task"]["run_details"]["run_history"]["runs"]
        runs.append(dict(r, id=str(uuid.uuid4()), recorded_status="completed",
                         scheduled_for="2026-12-27T14:18:26Z",
                         started_at="2026-12-27T14:42:00Z", completed_at="2026-12-27T15:01:00Z"))
        self.reject("idle")
        runs.pop()
        for start in ("2026-12-27T14:54:43Z","2026-12-27T14:55:00Z","2026-12-27T15:22:00Z"):
            r["started_at"] = start
            self.reject("idle", now="2026-12-27T15:23:00Z")
        r["started_at"] = "2026-12-27T14:54:44Z"
        r["scheduled_for"] = "2026-12-27T15:18:27Z"
        self.reject("idle")

    def test_new_occurrence_cannot_adopt_busy_even_with_exact_clock_proof(self):
        self.changed_start()
        self.successor()
        current, old = self.bundle["task"]["run_details"]["run_history"]["runs"]
        old["completed_at"] = "2026-12-27T15:19:57Z"
        self.reject("recover")
        self.reject("acquire")
        self.reject("idle", owned_sha=self.bundle["commit"]["sha"])

    def test_terminal_idle_clock_drift_requires_proof_and_new_slot(self):
        self.changed_start()
        self.advance_with_history("idle")
        self.successor()
        current, old = self.bundle["task"]["run_details"]["run_history"]["runs"]
        old["completed_at"] = "2026-12-27T15:19:57Z"
        self.reject("recover", proof=dict(proof(self.bundle), active_jobs=["issuer"]))
        self.reject("recover", commit=dict(self.bundle["commit"], lineage=[]))
        original = current["scheduled_for"]
        current["scheduled_for"] = old["scheduled_for"]
        self.reject("recover")
        current["scheduled_for"] = original
        self.move("recover")

    def test_v2_release_is_a_read_only_bridge(self):
        from run_lock import decode, encode
        self.move("acquire")
        self.move("release")
        c = self.bundle["commit"]
        v2 = decode(c)
        del v2["slot"], v2["closing"]
        c["message"] = encode(v2)
        self.assertTrue(c["message"].startswith("000003 v2 "))
        self.successor()
        self.move("acquire")
        self.assertTrue(self.bundle["commit"]["message"].startswith("000003 v3 "))

    def test_no_new_budget_from_repeated_slot_even_with_fresh_id(self):
        self.move("acquire")
        self.move("release")
        self.successor()
        current, old = self.bundle["task"]["run_details"]["run_history"]["runs"]
        current.update(scheduled_for=old["scheduled_for"], started_at="2026-12-27T15:18:40Z")
        self.reject("acquire", now="2026-12-27T15:18:50Z")

    def test_missing_or_ambiguous_current_slot_stops_before_acquisition(self):
        runs = self.bundle["task"]["run_details"]["run_history"]["runs"]
        runs.append(dict(runs[0], id=str(uuid.uuid4()), recorded_status="completed",
                         completed_at="2026-12-27T14:54:47Z"))
        self.reject("acquire")
        runs.pop()
        del runs[0]["scheduled_for"]
        self.reject("acquire")

    def test_read_only_effect_check_binds_current_transaction(self):
        self.move("acquire")
        self.reject("check")
        self.move("begin", phase="slot", transaction="one")
        self.assertEqual(propose(self.bundle, "check"),
                         dict(action="check", owned_sha=self.bundle["owned_sha"],
                              deadline="2026-12-27T15:21:44+00:00"))
        self.reject("check", transaction="another")
        self.reject("check", now="2026-12-27T15:21:44Z")
        self.reject("check", owned_sha="3"*40)

    def test_health_uses_anchored_clock_without_granting_ownership(self):
        import coordinator_health
        row = self.changed_start()
        row.update(recorded_status="completed", completed_at="2026-12-27T15:19:57Z")
        task = dict(self.bundle["task"], clock_commit=self.bundle["commit"])
        log = [(coordinator_health.utc("2026-12-27T15:14:18Z"), "verification_requests")]
        report = coordinator_health.summarize(task, True, lambda since: log)
        self.assertEqual(report["windows"][0]["verification_requests"], 1)
        self.assertIn("scheduler_start", report["windows"][0])
        self.reject("idle")
