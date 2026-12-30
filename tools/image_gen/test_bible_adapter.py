"""Synthetic frozen packet. No GitHub, production data or image access."""

from contextlib import redirect_stdout
from io import StringIO
import json
import unittest
from unittest.mock import patch

import bible_adapter as adapter

SCOPE = "20260101-joshua-example"
BASE = "production/portraits/" + SCOPE
AUTH = "docs/portrait-authorizations/" + SCOPE
REGISTRY = "art-direction/character-registry/joshua-v1.json"
IDS = [f"example-{i}" for i in range(8)]
PERSON = IDS[2]
KEY = "joshua/" + PERSON
PROMPT = "Warm ochre.\n  Keep the father’s brow.\n"


def encoded(obj):
    return json.dumps(obj).encode()


def fixture(*, stale_last=False):
    people = {p: dict(name=p.title(), profile={"version": 1}, anchors=["Joshua 1:1"]) for p in IDS}
    registry = encoded(dict(people=people, source=dict(path=adapter.PCE, sha256=adapter.PCE_SHA)))
    stages = dict.fromkeys(IDS, "adult")
    auth = encoded(
        dict(
            id=SCOPE,
            source_commit="a" * 40,
            stages=stages,
            max_calls=8,
            per_person=1,
            batch=[dict(book="joshua", registry=REGISTRY, ids=IDS)],
        )
    )
    rows = [
        dict(
            person_id=p,
            name=p.title(),
            registry=REGISTRY,
            registry_blob=adapter.blob(registry),
            profile_pointer=f"/people/{p}/profile",
            reference="Joshua 1:1",
            prompt=PROMPT + p,
        )
        for p in IDS
    ]
    rows[2]["prompt"] = PROMPT
    link = dict(child=KEY, parent="numbers/example-parent", trait="brow", reference="Joshua 1:1")
    note = dict(
        review=dict(individual="chin"),
        links=[link],
        regional_evidence=dict(period="example"),
        prompt_sha256=adapter.digest(PROMPT.encode()),
    )
    continuity = {
        "joshua/" + row["person_id"]: dict(
            note,
            links=[],
            review=dict(individual="chin", family_note="No other known relative"),
            prompt_sha256=adapter.digest(row["prompt"].encode()),
        )
        for row in rows
    }
    continuity[KEY] = note
    if stale_last:
        continuity["joshua/" + IDS[-1]]["prompt_sha256"] = "0" * 64
    inputs = encoded(dict(scope=SCOPE, source_commit="a" * 40, groups=[rows], continuity=continuity))
    review = dict(
        scope=SCOPE,
        reviewer="fixture",
        decision="approved",
        authorization_blob=adapter.blob(auth),
        inputs_blob=adapter.blob(inputs),
    )
    plan = dict(review, creatives={p: dict(stage_id=stages[p], creative_version=1) for p in IDS})
    files = {
        REGISTRY: registry,
        AUTH + ".json": auth,
        AUTH + "-inputs.json": inputs,
        BASE + "/review.json": encoded(review),
        BASE + "/storage-plan.json": encoded(plan),
    }
    for name in (
        "series_protocol",
        "series_policy",
        "series_producer",
        "verify_series_asset",
        "series_sheet",
    ):
        files[f"scripts/{name}.py"] = b"# fixture"
    release = encoded(
        dict(
            scope=SCOPE,
            decision="approved",
            new_portraits=IDS,
            max_new_calls=8,
            per_run_ceiling=24,
            per_person=1,
            derived=[p + "-key" for p in IDS] + ["comparison", "preview"],
            pins={k: adapter.digest(v) for k, v in files.items()},
        )
    )
    files[BASE + "/batch-release.json"] = release
    packet = dict(
        scope=SCOPE, release_sha256=adapter.digest(release), members=[[p, "adult", 1] for p in IDS]
    )
    files[adapter.MANIFEST] = encoded(
        dict(schema=1, decision="approved", purpose="read-verified-originals", packets=[packet])
    )
    return files


class BibleAdapterTests(unittest.TestCase):
    def test_roster_matches_each_preview_in_sheet_order_at_one_snapshot(self):
        commit = "b" * 40
        files = fixture()
        read = files.__getitem__
        with patch.object(adapter, "_snapshot", return_value=read) as snapshot:
            out = adapter.preview_roster(commit, SCOPE)
        snapshot.assert_called_once_with(commit, adapter.ROOT)
        self.assertTrue(out["preview_only"])
        self.assertFalse(out["render_authorized"])
        self.assertEqual(out["guide_commit"], commit)
        self.assertEqual(out["scope"], SCOPE)
        self.assertEqual(out["release_sha256"], adapter.digest(files[BASE + "/batch-release.json"]))
        self.assertEqual(out["requests"], [adapter._build(read, commit, SCOPE, p) for p in IDS])
        self.assertEqual([r["metadata"]["sheet"]["ordinal"] for r in out["requests"]], list(range(1, 9)))
        self.assertTrue(all(not r["metadata"]["render_authorized"] for r in out["requests"]))

    def test_stale_eighth_prompt_emits_no_partial_roster(self):
        out, err = StringIO(), StringIO()
        files = fixture(stale_last=True)
        with patch.object(adapter, "_snapshot", return_value=files.__getitem__), redirect_stdout(out):
            with patch("sys.stderr", err), self.assertRaises(SystemExit) as stop:
                adapter.main(["--commit", "b" * 40, SCOPE, "--roster"])
        self.assertEqual(stop.exception.code, 2)
        self.assertIn("stale continuity", err.getvalue())
        self.assertEqual(out.getvalue(), "")

    def test_roster_requires_matching_full_commit_and_exclusive_selector(self):
        with self.assertRaisesRegex(ValueError, "full guide commit"):
            adapter.preview_roster("main", SCOPE)
        for extra in ([], [PERSON, "--roster"]):
            with patch("sys.stderr", StringIO()), self.assertRaises(SystemExit) as stop:
                adapter.main(["--commit", "b" * 40, SCOPE, *extra])
            self.assertEqual(stop.exception.code, 2)

    def test_preserves_frozen_cues_prompt_bytes_and_sheet_order(self):
        result = adapter._build(fixture().__getitem__, "b" * 40, SCOPE, PERSON)
        self.assertEqual(result["prompt"], PROMPT)
        self.assertEqual(result["references"], [])
        self.assertEqual(result["subject"], PERSON + "-adult")
        m = result["metadata"]
        self.assertEqual(m["prompt_bytes"], len(PROMPT.encode()))
        self.assertEqual(m["continuity"]["links"][0]["parent"], "numbers/example-parent")
        self.assertEqual(m["sheet"]["ordinal"], 3)
        self.assertEqual(m["sheet"]["members"], IDS)
        self.assertEqual(m["sheet"]["labels"][2], PERSON.title())
        self.assertEqual(len(m["sheet"]["derived"]), 10)
        self.assertTrue(m["preview_only"] and m["owner_likeness_required"])
        self.assertFalse(m["render_authorized"])

    def test_changed_inputs_or_unknown_person_fail(self):
        files = fixture()
        with self.assertRaisesRegex(ValueError, "Outside"):
            adapter._build(files.__getitem__, "b" * 40, SCOPE, "unlisted")
        files[AUTH + "-inputs.json"] += b" "
        with self.assertRaisesRegex(ValueError, "Changed release input"):
            adapter._build(files.__getitem__, "b" * 40, SCOPE, PERSON)

    def test_only_pinned_commit_ids(self):
        with self.assertRaisesRegex(ValueError, "full guide commit"):
            adapter.preview("main", SCOPE, PERSON)

    def test_visual_pin_requires_exact_version_and_approval(self):
        scope, person = "20260101-numbers-example", "example-parent"
        key = "numbers/" + person
        path = f"production/portraits/{scope}/receipts/{person}.json"
        record = f"production/portraits/keys/{scope}/owner-decisions.json"
        original = dict(backend="s3", version_id="a/B+c=", sha256="f" * 64)
        files = {path: encoded(dict(person_id=person, original=original))}
        decision = dict(
            person_id=person,
            decision="owner_approved_likeness",
            original=original,
            receipt=dict(path=path, sha256=adapter.digest(files[path])),
        )
        files[record] = encoded(dict(decisions=[decision]))
        edge = dict(
            parent=key,
            child=KEY,
            visual=dict(
                person=key, packet=scope, version_id=original["version_id"], sha256=original["sha256"]
            ),
        )
        self.assertEqual(adapter._reference(files.__getitem__, edge)["use"], "editorial-only")
        with self.assertRaises(ValueError):
            adapter._reference(
                files.__getitem__, dict(edge, visual=dict(edge["visual"], version_id="other"))
            )
        decision["decision"] = "pending"
        files[record] = encoded(dict(decisions=[decision]))
        with self.assertRaises(ValueError):
            adapter._reference(files.__getitem__, edge)
