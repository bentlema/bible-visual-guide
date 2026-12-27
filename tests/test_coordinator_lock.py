import importlib.util
from pathlib import Path
import unittest
import uuid

path = Path(__file__).resolve().parents[1] / "scripts" / "coordinator_lock.py"
spec = importlib.util.spec_from_file_location("coordinator_lock", path)
lock = importlib.util.module_from_spec(spec)
spec.loader.exec_module(lock)


class ExclusiveWriter(unittest.TestCase):
    def test_exclusion_and_release(self):
        a, b = str(uuid.uuid4()), str(uuid.uuid4())
        current = dict(sha=lock.SEED, tree=dict(sha="f"*40))
        first = lock.transition(current, "acquire", a)
        self.assertEqual(first["tree_sha"], current["tree"]["sha"])
        current.update(sha="1"*40, message=first["message"], parents=[dict(sha=lock.SEED)])
        for action in ("acquire", "release"):
            with self.assertRaises(ValueError):
                lock.transition(current, action, b)
        current.update(sha="2"*40, message=lock.transition(current, "release", a)["message"])
        self.assertEqual(lock.transition(current, "acquire", b)["parent_sha"], "2"*40)


class ConnectorLock(unittest.TestCase):
    def test_authenticated_read_paths_and_stops(self):
        import subprocess
        subprocess.run(["node", str(Path(__file__).with_name("lock_lookup.js"))],
                       check=True, timeout=15)
