"""Disposable two-slot publication exercise; run with Python from any directory.

Reads the source ledger/manifest and writes only a temporary bare Git repository.
Uses synthetic state transitions. It cannot verify scheduler identity, live CI,
provider calls, image transport, or production admission.
"""
import hashlib
import json
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory
import unittest

ROOT = Path(__file__).resolve().parents[3]
PORTRAITS = ROOT / "production/portraits"
SLOTS = {
    "first": ("levi", "judah", "dan", "naphtali", "gad"),
    "second": ("asher", "issachar", "zebulun", "dinah", "joseph"),
}
REF = "refs/heads/main"


def git(directory, *args, data=None, check=True):
    return subprocess.run(
        ["git", "-c", "user.name=Qualification", "-c", "user.email=fixture@example.invalid",
         "-C", str(directory), *args],
        input=data, capture_output=True, text=True, check=check,
    )


class PublicationExercise(unittest.TestCase):
    def setUp(self):
        temporary = TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.directory = Path(temporary.name)
        git(self.directory, "init", "--bare")
        self.baseline = json.loads((PORTRAITS / "ledger.json").read_text())
        entries = json.loads((PORTRAITS / "manifest.json").read_text())["entries"]
        people = {entry["person_id"]: entry for entry in entries}
        candidates = SLOTS["first"] + SLOTS["second"]
        self.assertEqual(len(set(candidates)), 10)
        self.assertTrue(set(candidates).isdisjoint(self.baseline["assignments"]))
        for person in candidates:
            prompt = people[person]["prompt"]
            self.assertEqual(hashlib.sha256((ROOT / prompt["path"]).read_bytes()).hexdigest(),
                             prompt["sha256"])
        self.base = self.commit(self.baseline)
        git(self.directory, "update-ref", REF, self.base, "0" * len(self.base))
        self.calls = []
        self.halted = False

    def commit(self, state, parent=None):
        blob = git(self.directory, "hash-object", "-w", "--stdin",
                   data=json.dumps(state, sort_keys=True)).stdout.strip()
        tree = git(self.directory, "mktree", data=f"100644 blob {blob}\tledger.json\n").stdout.strip()
        parents = ["-p", parent] if parent else []
        return git(self.directory, "commit-tree", tree, *parents, "-m", "fixture").stdout.strip()

    def rows_at(self, revision):
        return json.loads(git(self.directory, "show", revision + ":ledger.json").stdout)

    def draft(self, base, slot, person, state):
        rows = self.rows_at(base)
        assignments = rows["assignments"]
        if person not in SLOTS[slot]:
            raise ValueError("person outside slot")
        if self.halted and state == "dispatched":
            raise ValueError("dispatch suspended")
        previous = assignments.get(person)
        if state == "dispatched" and previous is not None:
            raise ValueError("attempt already recorded")
        if state == "saved" and previous != {"fixture_slot": slot, "state": "dispatched"}:
            raise ValueError("save requires own dispatch")
        assignments[person] = {"fixture_slot": slot, "state": state}
        return self.commit(rows, base)

    def advance(self, slot, person, state):
        parent = git(self.directory, "rev-parse", REF).stdout.strip()
        child = self.draft(parent, slot, person, state)
        git(self.directory, "update-ref", REF, child, parent)

    def simulate(self, uncertain):
        first, second = SLOTS["first"][0], SLOTS["second"][0]
        # Both writers absorbed the same head before either published.
        left = self.draft(self.base, "first", first, "dispatched")
        right = self.draft(self.base, "second", second, "dispatched")
        git(self.directory, "update-ref", REF, left, self.base)
        stale = git(self.directory, "update-ref", REF, right, self.base, check=False)
        self.assertNotEqual(stale.returncode, 0)
        self.assertEqual(git(self.directory, "rev-parse", REF).stdout.strip(), left)
        self.advance("second", second, "dispatched")
        for index in range(5):
            wave = [(slot, people[index]) for slot, people in SLOTS.items()]
            for slot, person in wave:
                if index:
                    self.advance(slot, person, "dispatched")
                self.calls.append(person)  # counted fake provider

            # Receive in reverse dispatch order. Stage known returns before
            # publication so they can still settle after an uncertain result.
            returned = []
            for slot, person in reversed(wave):
                if person == uncertain:
                    self.halted = True
                else:
                    returned.append((slot, person))
            for slot, person in returned:
                self.advance(slot, person, "saved")
            if self.halted:
                break

        last = next((people.index(uncertain) for people in SLOTS.values()
                     if uncertain in people), 4)
        final = self.rows_at(REF)
        expected_calls = []
        for index in range(last + 1):
            for slot, people in SLOTS.items():
                person = people[index]
                expected_calls.append(person)
                self.assertEqual(final["assignments"].pop(person),
                                 {"fixture_slot": slot, "state": "dispatched" if person == uncertain else "saved"})
        self.assertEqual(self.calls, expected_calls)
        self.assertEqual(final, self.baseline)
        with self.assertRaisesRegex(ValueError, "outside slot"):
            self.advance("second", first, "dispatched")
        if uncertain:
            before = git(self.directory, "rev-parse", REF).stdout.strip()
            for slot, people in SLOTS.items():
                for person in people[last + 1:]:
                    with self.assertRaisesRegex(ValueError, "dispatch suspended"):
                        self.advance(slot, person, "dispatched")
            self.assertEqual(git(self.directory, "rev-parse", REF).stdout.strip(), before)
        else:
            with self.assertRaisesRegex(ValueError, "already recorded"):
                self.advance("first", first, "dispatched")

    def test_disjoint_first_attempts(self):
        self.simulate(None)

    def test_uncertain_second_return(self):
        self.simulate("judah")

    def test_uncertainty_before_sibling_return(self):
        self.simulate("issachar")


if __name__ == "__main__":
    unittest.main()
