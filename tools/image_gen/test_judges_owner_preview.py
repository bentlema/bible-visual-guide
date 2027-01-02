"""Synthetic tests. The review projection never changes its inputs."""

from copy import deepcopy
from hashlib import sha256
import unittest
from unittest.mock import patch

import judges_owner_preview as view


class OwnerPreviewTests(unittest.TestCase):
    def setUp(self):
        digest = sha256(b"example").hexdigest()
        pin = patch.object(view, "PROMPT", digest)
        pin.start()
        self.addCleanup(pin.stop)
        self.version = dict(asset_id=view.ASSET, source_id=view.SOURCE, stage="adult",
                            slot="primary", version="v001", authority="Delegated reviewer",
                            sheet="Judges 07", decision="escalated", sha256=None,
                            prompt="example", prompt_sha256=digest)
        self.person = dict(id=view.PERSON, state="escalated", portraits=[self.version])
        self.catalog = dict(as_of="2026-12-31T01:52:36Z", characters=[self.person])

    def test_preview_keeps_both_decisions(self):
        original = deepcopy(self.catalog)
        result = view.preview(self.catalog, [])
        self.assertTrue(result["preview_only"])
        self.assertEqual(result["baseline"]["decision"], "escalated")
        self.assertEqual(result["verified_review"]["decision"], "approve")
        self.assertEqual(self.catalog, original)

    def test_changed_inputs(self):
        for row, key, value in (
            (self.catalog, "as_of", "later"), (self.person, "state", "held"),
            (self.person, "preferred_portraits", {"adult/primary": "later"}),
            (self.person, "approved_revisions", ["later"]), (self.version, "version", "v002"),
            (self.version, "prompt", "changed"), (self.version, "source_id", "different"),
            (self.version, "sha256", "a" * 64), (self.version, "decision", "revise"),
        ):
            with self.subTest(field=key), patch.dict(row, {key: value}):
                with self.assertRaises(ValueError):
                    view.preview(self.catalog, [])
        with self.assertRaises(ValueError):
            view.preview(self.catalog, [view.ASSET])
        self.person["portraits"].append(deepcopy(self.version))
        with self.assertRaises(ValueError):
            view.preview(self.catalog, [])
