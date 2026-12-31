"""Offline boundary tests. No artwork or credentials required."""
import hashlib
import io
import unittest
from unittest.mock import Mock

from tools.image_gen.private_family import FAMILY, Receipt, read_family


class FamilyTest(unittest.TestCase):
    def setUp(self):
        self.s3 = Mock()
        self.data = {}
        self.rows = {}
        for i, source in enumerate(FAMILY):
            data = source.encode()
            self.data[source] = data
            self.rows[source] = Receipt(source, f"final/{source}/image.png", str(i), len(data),
                                        hashlib.sha256(data).hexdigest())
        self.s3.get_object.side_effect = self.fetch

    def fetch(self, Bucket, Key, VersionId):
        self.assertEqual(Bucket, "test")
        Key = Key.removeprefix("final/").removesuffix("/image.png")
        self.assertEqual(VersionId, self.rows[Key].version)
        data = self.data[Key]
        return dict(VersionId=VersionId, ContentLength=len(data),
                    ContentType="image/png", ServerSideEncryption="AES256",
                    Body=io.BytesIO(data))

    def read(self, scopes=frozenset({"visual-bible/review"})):
        return read_family(self.s3, "test", self.rows, scopes)

    def test_order_and_exact_versions(self):
        self.assertEqual(self.read(), tuple(self.data.items()))
        self.assertEqual(self.s3.get_object.call_count, 3)

    def test_wrong_scope(self):
        with self.assertRaises(PermissionError):
            self.read({"other:review"})
        self.s3.get_object.assert_not_called()

    def test_scope_string_and_substituted_key(self):
        from dataclasses import replace
        with self.assertRaises(PermissionError):
            self.read("other-visual-bible/review")
        self.rows[FAMILY[0]] = replace(self.rows[FAMILY[0]], key="unrelated.png")
        with self.assertRaises(ValueError):
            self.read()
        self.s3.get_object.assert_not_called()

    def test_missing_mother(self):
        del self.rows[FAMILY[-1]]
        with self.assertRaises(ValueError):
            self.read()
        self.s3.get_object.assert_not_called()

    def test_substitute(self):
        self.rows[FAMILY[-1]] = self.rows[FAMILY[0]]
        with self.assertRaises(ValueError):
            self.read()
        self.s3.get_object.assert_not_called()

    def test_changed_bytes(self):
        self.data[FAMILY[-1]] = b"x" * len(self.data[FAMILY[-1]])
        with self.assertRaises(ValueError):
            self.read()

    def test_invalid_metadata(self):
        for field, value in dict(VersionId="latest", ContentLength=0,
                                 ContentType="text/plain", ServerSideEncryption=None).items():
            response = self.fetch("test", FAMILY[0], "0")
            response[field] = value
            self.s3.get_object.side_effect = None
            self.s3.get_object.return_value = response
            with self.subTest(field=field), self.assertRaises(ValueError):
                self.read()
            self.assertTrue(response["Body"].closed)
