"""Offline qualification of opt-in waves in disposable Git repositories."""
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

from PIL import Image

sys.path.append(str(Path(__file__).resolve().parents[1] / "scripts"))
import portrait_four as four
from series_policy import Packet
from series_protocol import ACCOUNT, BUCKET, REGION

SCOPE = "20261228-joshua-first-last"
PEOPLE = tuple(f"person-{n}" for n in range(8))


def packet(sha="a"*64):
    roster = dict(scope=SCOPE, members=[[p, "adult", 1] for p in PEOPLE], release_sha256=sha)
    return Packet(SCOPE, dict(decision="approved", schema=1, purpose="read-verified-originals", packets=[roster]))


def changes(kind, ids):
    return sorted(f"A\t{packet().BASE}/{kind}/{person}.json" for person in ids)


class Width(unittest.TestCase):
    def test_replay(self):
        for widths in ((4, 4), (2, 2, 4), (4, 2, 2), (2, 2, 2, 2)):
            offset, events = 0, []
            for width in widths:
                members = PEOPLE[offset:offset+width]
                source = str(offset)
                events.append((source, changes("charges", members)))
                charged, saved, sources, starts = four.replay(events, packet())
                self.assertEqual((charged, saved), (offset+width, offset))
                for member in members:
                    self.assertEqual((sources[member], starts[member]), (source, offset))
                    events.append((member, changes("receipts", [member])))
                offset += width
            self.assertEqual(four.replay(events, packet())[:2], (8, 8))
            with self.assertRaises(ValueError):
                four.replay(events + events, packet())

    def test_no_split_repeat_or_unfinished_wave(self):
        pair = [("1", changes("charges", PEOPLE[:2]))]
        receipts = [(p, changes("receipts", [p])) for p in PEOPLE[:2]]
        for invalid in (pair+pair, pair+[receipts[1]], pair+receipts+pair,
                        pair+receipts+[("2", changes("charges", PEOPLE[2:6]))],
                        [("1", changes("charges", PEOPLE[:1]))],
                        [("1", changes("charges", PEOPLE[:4]) + ["A\tdocs/extra.md"])]):
            with self.assertRaises(ValueError):
                four.replay(invalid, packet())

    def test_calls_time_and_closeout(self):
        four.budget(4, 20, 4, 1380, 1200)
        four.budget(2, 22, 2, 907, 727)
        for args in [(4,21,8,1400,1200), (4,0,3,1400,1200), (4,0,4,1379,1),
                     (4,0,8,1400,1221), (2,0,8,906,700), (2,0,8,1501,727),
                     (2,False,8,1000,727), (3,0,8,1500,10)]:
            with self.assertRaises(ValueError):
                four.budget(*args)


def put(path, record):
    data = four.transactions.encoded(record)
    four.transactions.create(Path(path), data)
    return four.digest(data)


def commit(message):
    four.git("add", "-A")
    four.git("-c", "user.name=Test", "-c", "user.email=test@example.org", "commit", "-qm", message)
    head = four.git("rev-parse", "HEAD")
    four.git("update-ref", "refs/remotes/origin/main", head)
    return head


class Wave(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.addCleanup(os.chdir, os.getcwd())
        self.scratch = Path(directory.name)
        repo = self.scratch / "guide"
        repo.mkdir()
        os.chdir(repo)
        four.git("init", "-q")
        pins = {name: put(name, {}) for name in four.PINS | {four.PIN}}
        self.packet = packet(put(packet().RELEASE, {"pins": pins}))
        self.rows = {p: dict(person_id=p, name=p, reference="Joshua 2:1", prompt="Render " + p) for p in PEOPLE}
        self.base = commit("Release")
        for target, name, value in ((four.producer, "load", (self.packet, self.rows)),
                                    (four.producer, "check_archived_recovery", None),
                                    (four.producer.legacy, "excluded", set())):
            mock = patch.object(target, name, return_value=value)
            mock.start()
            self.addCleanup(mock.stop)

    def prepare(self, people, write=True):
        return four.prepare(self.packet, self.rows, people, charged=0, available=4,
                            remaining=1400, estimate=1200, write=write)

    def test_pins_and_legacy_fallback(self):
        Path(self.packet.RELEASE).unlink()
        self.assertFalse(four.enabled(packet(put(self.packet.RELEASE, {"pins": {}}))))
        legacy = packet(four.digest(Path(self.packet.RELEASE).read_bytes()))
        self.assertEqual(four.state(legacy)[:2], (0,0))
        Path(self.packet.RELEASE).unlink()
        partial = packet(put(self.packet.RELEASE, {"pins": {four.PIN: "0"*64}}))
        with self.assertRaises(ValueError):
            four.state(partial)

    def test_hold_duplicate_and_changed_sibling(self):
        four.producer.legacy.excluded.return_value = {PEOPLE[2]}
        with self.assertRaises(ValueError):
            self.prepare(PEOPLE[:4])
        four.producer.legacy.excluded.return_value = set()
        files = self.prepare(PEOPLE[:4], False)
        self.assertFalse(any(Path(p).exists() for p in files))
        self.prepare(PEOPLE[:4])
        path = Path(files[1])
        record = four.parse(path.read_bytes())
        record["charged_at"] = "2026-01-01T00:00:00+00:00"
        path.write_bytes(four.transactions.encoded(record))
        head = commit(four.SUBJECT + "Charge")
        with self.assertRaises(ValueError):
            four.validate(self.base, head)
        with self.assertRaises(ValueError):
            self.prepare(PEOPLE[:4])

    def test_real_charge_request_and_receipt(self):
        self.prepare(PEOPLE[:4])
        charge = commit(four.SUBJECT + "Charge")
        four.validate(self.base, charge)
        person = PEOPLE[0]
        image = self.scratch / "fixture.png"
        Image.new("RGB", (12, 12), "white").save(image)
        args = (self.packet, self.rows)
        with self.assertRaises(ValueError):
            four.source_request(*args, PEOPLE[1], image, charge)
        req = four.source_request(*args, person, image, charge)
        path = Path(four.producer.REQUESTS) / (req["request_id"] + ".json")
        shared = dict(issuer_commit="d"*40, issuer_run=20, ticket_sha256="e"*64, version_id="v1")
        sha = put(path, dict(schema=1, purpose="verify-production-asset", request=req, s3_request_id="AB", **shared))
        verify = commit(four.SUBJECT + "Verify")
        four.validate(charge, verify)
        with self.assertRaises(ValueError):
            four.source_request(*args, person, image, charge)
        file = self.scratch / "verified.json"
        put(file, dict(status="verified", role="VisualBibleProductionVerifier", account=ACCOUNT, region=REGION,
                       bucket=BUCKET, encryption="AES256", unversioned_head_denied=True, bytes=req["size"],
                       sha256=req["sha256"], content_type="image/png", key=four.protocol.target(req)[0],
                       source_commit=charge, source_sha256=req["source_sha256"], request_id=req["request_id"],
                       verification_commit=verify, verification_request_sha256=sha, verification_run=21, **shared))
        four.finalize(*args, person, path, file)
        receipt = commit(four.SUBJECT + "Receipt")
        four.validate(verify, receipt)
        self.assertEqual(four.state(self.packet)[:2], (4,1))
        with self.assertRaises(ValueError):
            four.source_request(*args, PEOPLE[1], image, charge)
        with self.assertRaises(ValueError):
            four.finalize(*args, person, path, file)
        with self.assertRaises(ValueError):
            self.prepare(PEOPLE[4:])

    def test_private_pixel_rebuild(self):
        packet = self.packet
        def fixture(scope, base, row, scratch, commit):
            person = row["person_id"]
            path = scratch / (person + ".png")
            Image.new("RGB", (240, 100), (PEOPLE.index(person)*20, 80, 80)).save(path)
            pin = dict(path=str(path), sha256=four.digest(path.read_bytes()))
            return dict(person_id=person, original=pin), dict(row, original=pin)

        dest = self.scratch / "outputs"
        with patch.object(four, "complete", return_value=(packet, self.rows)), \
             patch.object(four.sheet, "local_member", side_effect=fixture), \
             patch.object(four.sheet, "check_plan") as check:
            path = four.build(SCOPE, self.base, self.scratch, dest)
            check.assert_called_once()
            self.assertEqual(len(four.parse(path.read_bytes())["assets"]), 10)
            self.assertEqual(len(list(dest.iterdir())), 10)
            with self.assertRaises(ValueError):
                four.build(SCOPE, self.base, self.scratch, self.scratch / "again")
