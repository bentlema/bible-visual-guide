from datetime import datetime, timedelta, timezone
import hashlib
from pathlib import Path
import secrets
import subprocess
import sys
import tempfile
import unittest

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
