"""Count actual saved versions. A charge, an approval and a retried read each count zero."""
from datetime import datetime, timedelta, timezone
import hashlib
import json
from pathlib import Path
import sys
import tempfile
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
from portrait_throughput import report


class RateTests(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.root = Path(directory.name).resolve()
        self.at = datetime(2026, 12, 14, 13, tzinfo=timezone.utc)
        self.path = self.root / 'production/portraits/ledger.json'
        self.path.parent.mkdir(parents=True)
        self.rows = {'unresolved': {'state': 'dispatched'}}

    def put(self, name, data):
        (self.root / name).write_bytes(data)
        return {'path': name, 'bytes': len(data), 'sha256': hashlib.sha256(data).hexdigest()}

    def save(self, name, seconds):
        original = self.put(name, name.encode())
        receipt = self.put(name + '.json', json.dumps({'original': original}).encode())
        self.rows[name] = dict(state='saved', original=original, receipt=receipt,
                               saved_at=(self.at - timedelta(seconds=seconds)).isoformat())

    def measure(self):
        self.path.write_text(json.dumps({'assignments': self.rows}))
        return report(self.root, self.at)

    def test_rolling_counts_and_midnight(self):
        for name, seconds in [('old', 86400), ('prior', 86399), ('midnight', 21600), ('one', 3600),
                              ('one-v2', 60), ('future', -1)]:
            self.save(name, seconds)
        self.rows['one-v2']['person_id'] = 'one'
        result = self.measure()
        self.assertEqual(result['originals'], {'last_hour': 1, 'last_6_hours': 2, 'today_boise': 3,
                                                'last_24_hours': 4})
        self.assertEqual(result['distinct_identities_last_24_hours'], 3)

    def test_new_book_packets_discovered_without_double_counting(self):
        auth_dir = self.root / "docs/portrait-authorizations"
        auth_dir.mkdir(parents=True)
        for scope, person in [("first-scope", "one"), ("second-scope", "two")]:
            batch = self.path.parent / scope
            for directory in ("receipts", "charges", "originals"):
                (batch / directory).mkdir(parents=True)
            (auth_dir / (scope + ".json")).write_text("{}")
            charge = self.put(str((batch / "charges" / (person + ".json")).relative_to(self.root)), b"{}")
            original = self.put(str((batch / "originals" / (person + ".png")).relative_to(self.root)), person.encode())
            (batch / "receipts" / (person + ".json")).write_text(json.dumps(dict(
                person_id=person, charge_sha256=charge["sha256"], original=original, saved_at=self.at.isoformat())))
        self.assertEqual(self.measure()["originals"]["last_24_hours"], 2)
        self.save("two", 1)
        with self.assertRaisesRegex(ValueError, "Conflicting new-book receipt"):
            self.measure()

    def test_corruption_and_duplicates(self):
        self.save('one', 1)
        self.rows['other'] = self.rows['one']
        with self.assertRaises(ValueError):
            self.measure()
        del self.rows['other']
        (self.root / 'one').write_bytes(b'bad')
        with self.assertRaises(ValueError):
            self.measure()
