"""Synthetic Git histories only. Never request credentials or access S3."""
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch
import uuid

sys.path.append(str(Path(__file__).resolve().parents[1] / "scripts"))
import verify_review_group as group

SCOPE = "20261227-joshua-first-last"
BASE = "production/portraits/" + SCOPE
PLAN = "production/portraits/keys/" + SCOPE + "/asset-plan.json"
PEOPLE = [f"person-{n}" for n in range(8)]
FILES = [p + "-key" for p in PEOPLE] + ["comparison", "preview"]


def put(path, row):
    data = json.dumps(row, sort_keys=True).encode()
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    Path(path).write_bytes(data)
    return group.digest(data)


def git(*args):
    return subprocess.check_output(["git", *args], text=True).strip()


def commit(subject):
    git("add", "-A")
    git("-c", "user.name=test", "-c", "user.email=test@example.org", "commit", "-qm", subject)
    return git("rev-parse", "HEAD")


class ReviewGroup(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.addCleanup(os.chdir, os.getcwd())
        os.chdir(directory.name)
        git("init", "-q")
        prefix = "docs/portrait-authorizations/" + SCOPE
        paths = {prefix + ".json", prefix + "-inputs.json", "art-direction/character-registry/joshua-v1.json",
                 BASE + "/review.json", BASE + "/storage-plan.json", "scripts/series_protocol.py",
                 "scripts/series_producer.py", "scripts/series_policy.py", "scripts/verify_series_asset.py",
                 "scripts/series_sheet.py"} | group.PINS
        self.pins = {path: put(path, {}) for path in paths}
        self.release()
        members = []
        for person in PEOPLE:
            member = {"person_id": person, "original": {"key": person}}
            for kind in ("charge", "receipt"):
                path = f"{BASE}/{kind}s/{person}.json"
                sha = put(path, {"original": member["original"]})
                member[kind] = {"path": path, "sha256": sha}
            members.append(member)
        self.assets = []
        for stem in FILES:
            ext, mime = ("jpg", "jpeg") if stem == "comparison" else ("png", "png")
            key = f"people/comparison-keys/joshua/{SCOPE}/{stem}/v001/original.{ext}"
            self.assets.append(dict(key=key, content_type="image/" + mime, size=10,
                                    sha256=group.digest(stem.encode())))
        self.sha = put(PLAN, dict(packet_id=SCOPE, members=members, assets=self.assets))
        self.source = commit("Plan")

    def release(self):
        sha = put(BASE + "/batch-release.json", dict(scope=SCOPE, decision="approved", new_portraits=PEOPLE,
                  derived=FILES, max_new_calls=8, per_run_ceiling=24, per_person=1, pins=self.pins))
        put(group.ACTIVE, dict(decision="approved", schema=1, purpose="read-verified-originals",
            packets=[dict(scope=SCOPE, members=[[p, "adult", 1] for p in PEOPLE], release_sha256=sha)]))

    def row(self, i):
        asset = dict(kind="comparison", book="joshua", packet_id=SCOPE, asset_id=FILES[i], creative_version=1)
        req = dict(schema=1, purpose="production-asset-upload", request_id=str(uuid.uuid4()), asset=asset,
                   source_commit=self.source, source_sha256=self.sha, nonce=f"{100+i:064x}",
                   **{k: self.assets[i][k] for k in ("content_type", "size", "sha256")})
        return dict(schema=1, purpose="verify-production-asset", request=req, version_id=f"version{i}",
                    issuer_commit=f"{i//4+1:040x}", issuer_run=i//4+10, ticket_sha256=f"{200+i:064x}",
                    s3_request_id=f"REQUEST{i}")

    def push(self, start=0, rows=None, subject=None):
        if rows is None:
            rows = [self.row(i) for i in range(start, min(10, start + 4))]
        for row in rows:
            put(group.REQUESTS + row["request"]["request_id"] + ".json", row)
        parent = git("rev-parse", "HEAD")
        head = commit(subject or f"Verify review group {SCOPE} {start}")
        return dict(group.single.CONTEXT, PUSH_BEFORE=parent, GITHUB_SHA=head, GITHUB_RUN_ID="107")

    def test_all_groups_per_asset_readback_and_later_offline_replay(self):
        first = self.push()
        self.assertEqual(len(group.validate(first)), 4)
        self.assertEqual(len(group.validate(self.push(4))), 4)
        final = self.push(8)
        with patch.object(group.single, "verify", side_effect=lambda row, env: {"version_id": row["version_id"]}) as fn:
            evidence = group.verify(final)
        self.assertEqual(fn.call_count, 2)
        self.assertEqual([r["version_id"] for r in evidence], ["version8", "version9"])
        self.assertEqual({r["verification_commit"] for r in evidence}, {final["GITHUB_SHA"]})
        self.assertEqual(len({r["verification_request_sha256"] for r in evidence}), 2)
        self.assertEqual(len(group.read_group(first)), 4)
        with self.assertRaises(ValueError):
            group.validate(first)

    def test_partial_readback_stops_without_replay(self):
        event = self.push()
        with patch.object(group.single, "verify", side_effect=[{}, ValueError("readback")]) as fn:
            with self.assertRaisesRegex(ValueError, "readback"):
                group.verify(event)
        self.assertEqual(fn.call_count, 2)

    def test_event_and_single_compatibility(self):
        req = self.row(0)["request"]
        group.check_single({"asset": {"kind": "portrait"}}, self.source)
        with self.assertRaises(ValueError):
            group.check_single(req, self.source)
        event = self.push()
        for bad in (dict(GITHUB_ACTOR="other"), dict(GITHUB_RUN_ATTEMPT="2"),
                    dict(PUSH_BEFORE=event["GITHUB_SHA"])):
            with self.assertRaises(ValueError):
                group.validate({**event, **bad})

    def test_existing_release_stays_single_only(self):
        for name in group.PINS:
            del self.pins[name]
        self.release()
        head = commit("Legacy")
        group.check_single(self.row(0)["request"], head)
        with self.assertRaises(ValueError):
            group.validate(self.push())

    def test_incomplete_or_wrong_slots(self):
        with self.assertRaises(ValueError):
            group.validate(self.push(4))
        with self.assertRaises(ValueError):
            group.validate(self.push(8))

    def test_replay_after_removing_requests(self):
        self.push()
        for path in Path(group.REQUESTS).glob("*.json"):
            path.unlink()
        commit("Delete")
        with self.assertRaises(ValueError):
            group.validate(self.push())

    def test_previous_group_checked_again(self):
        rows = [self.row(i) for i in range(4)]
        rows[0]["issuer_run"] += 100
        self.push(rows=rows)
        with self.assertRaises(ValueError):
            group.validate(self.push(4))

    def test_modified_release_and_stale_plan(self):
        put("scripts/review_group.py", {"changed": True})
        commit("Changed tool")
        with self.assertRaises(ValueError):
            group.validate(self.push())

    def test_extra_path(self):
        put("extra.json", {})
        with self.assertRaises(ValueError):
            group.validate(self.push())

    def test_finalized(self):
        put(PLAN.replace("asset-plan", "receipt"), {})
        commit("Finalized")
        with self.assertRaises(ValueError):
            group.validate(self.push())

    def test_malformed_group_is_rejected_before_aws(self):
        mutations = [
            lambda rows: rows.pop(),
            lambda rows: rows.__setitem__(0, self.row(5)),
            lambda rows: rows[0].update(issuer_commit="a"*40),
            lambda rows: rows[0].update(version_id=rows[1]["version_id"]),
            lambda rows: rows[0].update(ticket_sha256=rows[1]["ticket_sha256"]),
            lambda rows: rows[0]["request"].update(size=11),
            lambda rows: rows[0]["request"].update(source_commit="a"*40),
            lambda rows: rows[0]["request"]["asset"].update(kind="portrait"),
        ]
        for i, mutate in enumerate(mutations):
            with self.subTest(case=i), patch.object(group.single, "verify") as fn:
                git("checkout", "-q", "--detach", self.source)
                rows = [self.row(j) for j in range(4)]
                mutate(rows)
                with self.assertRaises(ValueError):
                    group.verify(self.push(rows=rows))
                fn.assert_not_called()
