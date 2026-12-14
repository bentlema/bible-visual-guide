from datetime import datetime, timedelta, timezone
import hashlib
from pathlib import Path
import secrets
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

SCRIPTS = Path(__file__).resolve().parents[1] / "scripts"
sys.path.insert(0, str(SCRIPTS))
import portrait_pair_transport as t


class MailboxTests(unittest.TestCase):
    def setUp(self):
        storage = tempfile.TemporaryDirectory()
        self.addCleanup(storage.cleanup)
        self.root = Path(storage.name)
        self.keys = {s: secrets.token_bytes(32) for s in ("first", "second")}
        self.futures = {}
        for i, (slot, key) in enumerate(self.keys.items()):
            directory = self.root / slot
            directory.mkdir()
            row = dict(session="fixture", dispatch=f"{i:032x}", parameters={"prompt":slot})
            deadline = (datetime.now(timezone.utc) + timedelta(minutes=1)).isoformat()
            self.futures[slot] = t.submit(directory, key, slot, slot, "a"*40, row, deadline)

    def test_immediate_capture_and_wrong_receiver(self):
        f = self.futures["first"]
        key = self.keys["first"]
        with self.assertRaisesRegex(ValueError, "authentication"):
            t.take(f.directory, self.keys["second"], "fixture", "first")
        request = t.take(f.directory, key, "fixture", "first")
        self.assertEqual(request["parameters"], {"prompt":"first"})
        with self.assertRaises(FileExistsError):
            t.take(f.directory, key, "fixture", "first")
        data = b"fixture-original"
        t.complete(f.directory, key, dict(outcome="original-returned", bytes=len(data),
                   sha256=hashlib.sha256(data).hexdigest()), data)
        self.assertEqual((f.directory / "original").read_bytes(), data)
        self.assertTrue(f.done())
        self.assertEqual(f.result()["original_bytes"], data)

    def test_unknown_result_prevents_sibling_consumption(self):
        f = self.futures["first"]
        t.take(f.directory, self.keys["first"], "fixture", "first")
        t.complete(f.directory, self.keys["first"], {"outcome":"unknown"})
        with self.assertRaisesRegex(ValueError, "Ambiguous"):
            f.result()
        with self.assertRaisesRegex(ValueError, "suspended"):
            t.take(self.futures["second"].directory, self.keys["second"], "fixture", "second")

    def test_separate_process_attestation(self):
        slot = "second"
        directory = self.root / "proof"
        key = self.keys[slot]
        secret_file = self.root / "receiver-key"
        secret_file.write_bytes(key)
        t.challenge(directory, key, slot, "external-execution", "fixture")
        subprocess.run([sys.executable, SCRIPTS / "portrait_pair_transport.py", "attest", directory,
                        secret_file, "--slot", slot, "--execution", "external-execution",
                        "--session", "fixture"], check=True)
        t.consume_attestation(directory, key, slot, "external-execution", "fixture")
        with self.assertRaises(FileExistsError):
            t.consume_attestation(directory, key, slot, "external-execution", "fixture")

    def test_cli_input_failures_suspend_all_grants(self):
        cases = [("return", "{"), ("uncertain", "{"), ("return", "{}")]
        for index, (operation, metadata) in enumerate(cases):
            with self.subTest(operation=operation, metadata=metadata):
                root = self.root / str(index)
                slot = root / "first"
                slot.mkdir(parents=True)
                key = self.keys["first"]
                deadline = (datetime.now(timezone.utc) + timedelta(minutes=1)).isoformat()
                row = dict(session="fixture", dispatch=f"{index:032x}", parameters={})
                request = t.submit(slot, key, "first", "person", "a"*40, row, deadline)
                t.take(request.directory, key, "fixture", "first")
                key_file = root / "key"
                key_file.write_bytes(key)
                metadata_file = root / "metadata.json"
                metadata_file.write_text(metadata)
                result = subprocess.run([sys.executable, SCRIPTS / "portrait_pair_transport.py",
                    operation, request.directory, key_file, "--metadata", metadata_file,
                    "--original", root / "missing.png"], capture_output=True)
                self.assertNotEqual(result.returncode, 0)
                self.assertTrue((root / "halted").is_file())

    def test_same_dispatch_cannot_be_released_to_another_slot(self):
        first = self.futures["first"]
        t.take(first.directory, self.keys["first"], "fixture", "first")
        request = first.request
        second = t.submit(self.root / "second", self.keys["second"], "second",
                          request["person"], request["charge"], request, request["expires_at"])
        with self.assertRaises(FileExistsError):
            t.take(second.directory, self.keys["second"], "fixture", "second")
        self.assertFalse((second.directory / "consumed").exists())

    def test_expiry_during_publication_spends_release_and_stops_sibling(self):
        first = self.futures["first"]
        with patch.object(t, "expired", side_effect=lambda stamp: (first.directory / "consumed").exists()):
            with self.assertRaisesRegex(ValueError, "expired during release"):
                t.take(first.directory, self.keys["first"], "fixture", "first")
        self.assertTrue((self.root / ("release-" + first.request["dispatch"])).exists())
        second = self.futures["second"]
        with self.assertRaisesRegex(ValueError, "suspended"):
            t.take(second.directory, self.keys["second"], "fixture", "second")

    def test_interrupted_release_fences_sibling_before_deadline(self):
        first = self.futures["first"]
        write_once = t.write_once

        def interrupted_write(path, data):
            if path == first.directory / "consumed":
                raise InterruptedError("writer stopped")
            write_once(path, data)

        with patch.object(t, "write_once", side_effect=interrupted_write):
            with self.assertRaises(InterruptedError):
                t.take(first.directory, self.keys["first"], "fixture", "first")
        second = self.futures["second"]
        with self.assertRaisesRegex(ValueError, "reconciliation"):
            t.take(second.directory, self.keys["second"], "fixture", "second")
        self.assertTrue((self.root / "halted").exists())
        self.assertFalse((second.directory / "consumed").exists())
