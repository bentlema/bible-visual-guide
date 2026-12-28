from pathlib import Path
import subprocess
import sys
import unittest


class CoordinatorCloseout(unittest.TestCase):
    def test_conditional_closeout_and_interruption(self):
        script = Path(__file__).with_name("close_coordinator.js")
        subprocess.run(["node", str(script), sys.executable], check=True, timeout=30)
