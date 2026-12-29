"""Synthetic scheduler replay. No live actions, AWS, credentials, uploads or production calls."""
from copy import deepcopy
from pathlib import Path
import subprocess
import sys
import unittest
from unittest.mock import patch
import uuid

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import roster_recovery as repair
from run_lock import CLOCK, TASK, TREE, acquisition, decode, encode, propose as ordinary


def at(time):
    return "2026-12-29T" + time + "+00:00"


def row(slot, started, completed=None):
    return dict(id=str(uuid.uuid4()), scheduled_for=at(slot), started_at=at(started),
                completed_at=at(completed) if completed else None,
                recorded_status="completed" if completed else "in_progress")


def child(parent, oid, message, stamp):
    return dict(sha=oid*40, parents=[dict(sha=parent["sha"])], tree=dict(sha=TREE),
                message=message, committed_at=at(stamp))


def advance(commit, oid, message, stamp):
    c = child(commit, oid, message, stamp)
    c.update(boundary=commit["boundary"],
             lineage=[{k:v for k,v in commit.items() if k not in ("boundary","lineage")}] + commit["lineage"])
    return c


def example():
    prior = row("00:18:26", "00:02:00", "00:19:31")
    old = row("01:18:26", "01:11:44.977610", "01:12:54")
    current = row("02:18:26", "01:54:43")
    tx = "joshua-two-rosters-" + old["id"][:8]
    parent = child(dict(sha="0"*40), "1", "000003 release " + str(uuid.uuid4()), "00:18:34")
    held = dict(task=TASK, run=old["id"], token=str(uuid.uuid4()), started=at("00:54:43.780272"),
                slot=old["scheduled_for"], deadline=at("01:21:43.780272"), heartbeat=at("01:01:10"),
                state="idle", phase="preflight", transaction="none", guide="a"*40, publisher="b"*40,
                closing=False, parent=parent["sha"])
    acquired = child(parent, "2", encode(held), "01:01:12")
    busy = dict(held, parent=acquired["sha"], phase="metadata", transaction=tx,
                state="busy", heartbeat=at("01:07:18.805500"))
    head = child(acquired, "3", encode(busy), "01:07:19")
    head.update(lineage=[acquired], boundary=parent)
    task = dict(id=TASK, is_enabled=True, run_details=dict(run_history=dict(runs=[current, old, prior])))
    audit = dict(transaction=tx, guideBase=held["guide"], publisherBase=held["publisher"],
                 guideHead="c"*40, publisherHead=held["publisher"], candidate="d"*40, landed=False,
                 manifestBlob="e"*40, scopes=["scope1", "scope2"], advisory_only=True,
                 guideCreated=at("01:07:27"), publisherCreated=at("01:07:36"),
                 guideStageStarted=at("01:07:32"), publisherStageStarted=at("01:07:41"),
                 guidePushed=at("01:08:06"), guideStageRun=1, publisherStageRun=2,
                 guideGuardRun=3, guideValidationRun=4, publisherGuardRun=None)
    proof = dict(history_complete=True, checkpoints_verified=True, unresolved=[], active_jobs=[],
                 divergent_stages=[], guide=audit["guideHead"], publisher=audit["publisherHead"],
                 rotation=dict(transaction=tx, busy_sha=head["sha"], manifest=audit["manifestBlob"],
                               scopes=audit["scopes"][:], candidate=audit["candidate"]))
    return dict(task=task, commit=head, expected_lock=head["sha"], busy_sha=head["sha"], proof=proof,
                transaction=tx, guide=proof["guide"], publisher=proof["publisher"], candidate=audit["candidate"],
                run_id=current["id"], entry_slot=current["scheduled_for"], entry_start=current["started_at"],
                terminal_row=deepcopy(old), audit=audit, action="promote", now=at("01:57:00"))


def landed(b):
    b["action"] = "idle"
    b["publisher"] = b["proof"]["publisher"] = b["candidate"]
    b["audit"].update(landed=True, publisherHead=b["candidate"], publisherGuardRun=5)


class Recovery(unittest.TestCase):
    def setUp(self):
        local = patch.object(repair, "validate_rotation")
        self.validate = local.start()
        self.addCleanup(local.stop)

    def reject(self, b):
        with self.assertRaises((ValueError, KeyError)):
            repair.propose(b)

    def test_single_forward_then_bound_closing_pair(self):
        b = example()
        prior = decode(b["commit"])
        self.assertEqual(repair.propose(b), dict(branch_name="main", expected_sha=prior["publisher"],
                                                sha=b["candidate"], force=False))
        landed(b)
        self.reject(dict(b, action="promote"))
        for action, state, oid in [("idle", "idle", "4"), ("release", "released", "5")]:
            b["action"] = action
            p = repair.propose(b)
            self.assertEqual((p["parent_sha"], p["tree_sha"]), (b["expected_lock"], TREE))
            head = advance(b["commit"], oid, p["message"], "01:57:00")
            acquisition(head)
            rec = decode(head)
            self.assertTrue(rec["closing"])
            self.assertEqual(rec["state"], state)
            self.assertTrue(all(rec[k] == prior[k] for k in CLOCK))
            b.update(commit=head, expected_lock=head["sha"])
            self.reject(b)  # Never repeat the same step.
        self.assertGreaterEqual(self.validate.call_count, 3)

    def test_health_separates_maintenance_from_the_original_run(self):
        import coordinator_health
        b = example()
        landed(b)
        for action, oid in (("idle", "4"), ("release", "5")):
            b["action"] = action
            head = advance(b["commit"], oid, repair.propose(b)["message"], "01:57:00")
            b.update(commit=head, expected_lock=head["sha"])
        task = dict(b["task"], clock_commit=head)
        log = [(repair.utc(at("01:57:00")), "verification_requests")]
        summary = coordinator_health.summarize(task, True, lambda since: log)
        first = summary["windows"][0]
        self.assertEqual(first["metadata_release_after_completion"], at("01:57:00"))
        self.assertEqual(first["scheduler_start"], at("01:11:44.977610"))
        self.assertEqual(first["start"], at("00:54:43.780272"))
        self.assertEqual(first["elapsed_seconds"], 1090)
        self.assertEqual(first["verification_requests"], 0)
        self.assertEqual(summary["state"], "alert")
        head["lineage"][1]["committed_at"] = at("01:14:11")
        with self.assertRaises(ValueError):
            coordinator_health.summarize(task, True, lambda since: log)

    def test_interruption_after_idle_can_only_release(self):
        b = example()
        landed(b)
        head = advance(b["commit"], "4", repair.propose(b)["message"], "01:57:00")
        b.update(commit=head, expected_lock=head["sha"], action="release")
        runs = b["task"]["run_details"]["run_history"]["runs"]
        runs[0].update(completed_at=at("01:59:00"), recorded_status="failed")
        new = row("03:18:26", "02:54:43")
        runs.insert(0, new)
        b.update(run_id=new["id"], entry_start=new["started_at"], entry_slot=new["scheduled_for"],
                 now=at("02:56:00"))
        self.assertEqual(repair.propose(b)["parent_sha"], head["sha"])
        self.reject(dict(b, action="promote"))
        self.reject(dict(b, expected_lock=b["busy_sha"]))

    def test_preserve_heartbeat_ancestry(self):
        b = example()
        before = b["commit"]
        marker = dict(decode(before), parent=before["sha"], heartbeat=at("01:09:00"), guide=b["guide"])
        head = advance(before, "4", encode(marker), "01:09:01")
        b.update(commit=head, expected_lock=head["sha"], busy_sha=head["sha"])
        b["proof"]["rotation"]["busy_sha"] = head["sha"]
        self.assertEqual(repair.propose(b)["sha"], b["candidate"])
        head["message"] = encode(dict(marker, guide="f"*40))
        self.reject(b)

    def test_never_inherit_or_widen_authority(self):
        b = example()
        with self.assertRaises(ValueError):
            ordinary(dict(b, token=str(uuid.uuid4()), phase="preflight"), "recover")
        for key, value in dict(action="idle", candidate="e"*40, entry_slot=at("03:18:26"),
                               entry_start=at("01:55:00"), now=at("02:18:43"), busy_sha="f"*40,
                               transaction="not-rosters", expected_lock="f"*40, publisher="f"*40).items():
            self.reject(dict(b, **{key:value}))
        for key, value in dict(state="idle", phase="pair", transaction="handoff",
                               token=str(uuid.uuid4()), closing=True).items():
            modified = deepcopy(b)
            modified["commit"]["message"] = encode(dict(decode(b["commit"]), **{key:value}))
            self.reject(modified)
        self.validate.side_effect = ValueError("Failed local policy")
        self.reject(b)

    def test_scheduler_stale_unknown_overlapping_or_forbidden(self):
        for i, changes in [(0, dict(started_at=at("01:56:00"))), (0, dict(recorded_status="failed")),
                           (1, dict(id=str(uuid.uuid4()))), (1, dict(started_at=at("00:54:43.780272"))),
                           (1, dict(scheduled_for=at("01:18:27"))), (1, dict(started_at=at("00:48:43"))),
                           (1, dict(completed_at=None)), (1, dict(recorded_status="in_progress")),
                           (2, dict(completed_at=at("01:01:11"))), (2, dict(scheduled_for=at("00:18:25")))]:
            b = example()
            runs = b["task"]["run_details"]["run_history"]["runs"]
            runs[i].update(changes)
            b["terminal_row"] = deepcopy(runs[1])
            self.reject(b)
        for extra in [row("03:18:26", "01:56:00"), row("00:01:26", "01:54:53", "01:55:00")]:
            b = example()
            b["task"]["run_details"]["run_history"]["runs"].append(extra)
            self.reject(b)

    def test_reject_stale_or_incomplete_evidence(self):
        b = example()
        for name, value in dict(publisherStageRun=1, guideGuardRun=None, guideBase="0"*40,
                                guidePushed=at("01:11:44"), publisherCreated=at("01:11:46"),
                                guideStageStarted=at("01:07:11"), manifestBlob="f"*40,
                                guideHead="a"*40, landed=True, scopes=[]).items():
            self.reject(dict(b, audit=dict(b["audit"], **{name:value})))
        for name in ("active_jobs", "unresolved", "divergent_stages", "checkpoints_verified", "history_complete"):
            self.reject(dict(b, proof=dict(b["proof"], **{name:["unknown"]})))
        for stamp in ("01:01:01", "01:11:44"):
            self.reject(dict(b, commit=dict(b["commit"], committed_at=at(stamp))))
        landed(b)
        b["audit"]["publisherGuardRun"] = None
        self.reject(b)


class Connector(unittest.TestCase):
    def test_javascript(self):
        for name in ("roster_stages.js", "finish_rosters.js"):
            subprocess.run(["node", str(Path(__file__).with_name(name))], check=True, timeout=30)
