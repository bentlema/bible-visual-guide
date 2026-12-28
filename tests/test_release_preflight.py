"""Offline fixtures for advisory preflight. No credentials or publication."""
from copy import deepcopy
import io
import json
from pathlib import Path
import sys
from types import SimpleNamespace
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import release_preflight as pre


class ReleasePreflight(unittest.TestCase):
    def setUp(self):
        self.guide, self.publisher, self.root = ("a"*40, "b"*40, "c"*40)
        scopes = ["20261227-joshua-first", "20261227-joshua-second", "20261227-joshua-third"]
        self.manifest = pre.encoded(dict(packets=[dict(scope=s) for s in scopes]))
        self.files = {pre.producer.ACTIVE:self.manifest}
        self.packets, self.requests = {}, {}
        tree = [dict(path=pre.MANIFEST, sha=pre.blob(self.manifest), mode="100644", type="blob")]
        self.survey = dict(tree=dict(sha=self.root, truncated=False, tree=tree), snapshots=[])
        for i, scope in enumerate(scopes):
            packet = SimpleNamespace(SCOPE=scope, BASE=scope, KEYS="keys/"+scope, PEOPLE=["one","two"])
            self.packets[scope] = packet
            self.requests[scope] = {}
            snap = dict(scope=scope, schema=1, guide_head=self.guide, publisher_head=self.publisher,
                        manifest_sha256=pre.digest(self.manifest), read_ids=[], history_complete=True,
                        unresolved=[], issued=[], verified=[])
            self.survey["snapshots"].append(snap)
            for j in range(2):
                k = 10*i + j*2 + 1
                uid = f"92a22b50-420d-4919-a18e-39a7631b{k:04d}"
                request = dict(request_id=uid, asset={"scope":scope})
                self.requests[scope][j] = request
                tree.append(dict(path=pre.TICKETS+uid+".json", mode="100644",
                                 type="blob", sha=pre.blob(pre.encoded(request))))
                evidence = dict(issuer_run=k, verification_run=k+1, request_id=uid, sha256=f"{k:064x}",
                                issuer_commit=f"{k:040x}", verification_commit=f"{k+1:040x}")
                raw = pre.encoded(dict(verification=evidence))
                self.files[scope + "/receipts/" + packet.PEOPLE[j] + ".json"] = raw
                snap["issued"].append(uid if j else request)
                snap["verified"].append(dict(receipt_blob=pre.blob(raw),
                    verification_sha256=pre.evidence_digest(evidence)) if j else evidence)
        self.enterContext(patch.object(Path, "read_bytes", lambda p:self.files[str(p)]))
        self.enterContext(patch.object(pre.recovery, "current_head", return_value=self.guide))
        self.enterContext(patch.object(pre.producer, "load", side_effect=lambda s:(self.packets[s], {})))
        self.scan = self.enterContext(patch.object(pre.recovery, "guide_requests_many",
                                                    return_value=self.requests))
        self.replay = self.enterContext(patch.object(pre.recovery, "packet_report", side_effect=lambda
            packet, *args:dict(scope=packet.SCOPE)))

    def run_report(self, survey):
        return pre.report(survey, self.publisher, self.root)

    def test_one_survey_complete_replay(self):
        report = self.run_report(self.survey)
        self.assertTrue(report["advisory_only"])
        self.assertEqual(len(report["scopes"]), 3)
        self.assertEqual(len(report["scopes"][-1]["verified"]), 2)
        self.scan.assert_called_once()
        self.assertEqual(self.replay.call_count, 3)
        for call in self.replay.call_args_list:
            packet, _, _, snap, requests = call.args
            self.assertEqual(snap["issued"], list(requests.values()))
            self.assertEqual(snap["verified"][1]["request_id"], requests[1]["request_id"])
        self.assertNotIn("request_id", json.dumps(report))

    def test_holds_on_changed_blobs_missing_scopes_and_ambiguity(self):
        def mutations(doc):
            snapshots, tree = doc["snapshots"], doc["tree"]
            return [
                lambda:snapshots.pop(), lambda:snapshots.reverse(),
                lambda:snapshots[0].update(history_complete=False),
                lambda:snapshots[1].update(unresolved=["stage"]),
                lambda:snapshots[0].update(publisher_head="1"*40),
                lambda:snapshots[2]["issued"].reverse(),
                lambda:snapshots[2]["verified"][0].update(issuer_run=1),
                lambda:snapshots[2]["verified"][1].update(receipt_blob="4"*40),
                lambda:snapshots[2]["verified"][1].update(verification_sha256="4"*64),
                lambda:tree.update(sha="1"*40), lambda:tree.update(truncated=True),
                lambda:tree["tree"].pop(), lambda:tree["tree"][0].update(sha="1"*40),
                lambda:tree["tree"][2].update(sha="1"*40),
                lambda:tree["tree"][2].update(mode="120000"),
                lambda:tree["tree"].append(tree["tree"][0])
            ]
        for i in range(len(mutations(self.survey))):
            doc = deepcopy(self.survey)
            mutations(doc)[i]()
            with self.subTest(i=i), self.assertRaises(pre.recovery.Hold):
                self.run_report(doc)

    def test_malformed_input_does_not_escape(self):
        with patch.object(sys, "argv", ["preflight", "--publisher-head", self.publisher,
                                        "--tree-sha", self.root]), \
                patch.object(sys, "stdin") as source, patch.object(sys, "stdout", io.StringIO()) as out:
            source.buffer = io.BytesIO(b'{"secret":1,"secret":2}')
            self.assertEqual(pre.main(), 2)
            self.assertNotIn("secret", out.getvalue())
            self.assertEqual(json.loads(out.getvalue())["action"], "hold")
