"""Keep the checked-in portrait inputs and their finite allowlist reproducible."""
from pathlib import Path
import subprocess
import sys
import unittest


class PublishedPortraitInputs(unittest.TestCase):
    def test_finite_issue_18_inputs(self):
        root = Path(__file__).resolve().parents[1]
        commands = (
            ("art-direction/character-registry/compile_manifest.py", "--check"),
            ("scripts/portrait_queue.py", "validate-manifest"),
        )
        for command in commands:
            with self.subTest(command=command):
                subprocess.run([sys.executable, *command], cwd=root, check=True, capture_output=True)
