"""Run the offline synthetic GitHub Actions audit, with no credentials."""
from pathlib import Path
from shutil import which
import subprocess
import unittest


class VerifyRuns(unittest.TestCase):
    def test_concurrent_gets_and_rejections(self):
        node = which("node")
        self.assertIsNotNone(node)
        subprocess.run([node, str(Path(__file__).with_name("verify_runs.js"))],
                       check=True, timeout=20, env={})
