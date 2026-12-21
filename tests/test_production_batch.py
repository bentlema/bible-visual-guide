"""Bounded continuation with immutable carry, offline only."""
import json
from pathlib import Path
import sys
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]/"scripts"))
import production_batch as batch
import s3_numbers_packet as packet
import assemble_s3_packet as assembly


class BatchTests(unittest.TestCase):
    def setUp(self):
        self.rows = packet.qualification(batch.SCOPE)
        self.base = Path(batch.BASE)
        self.doc = dict(scope=batch.SCOPE, carry=batch.PEOPLE[0], new_portraits=list(batch.PEOPLE[1:]),
                        derived=list(batch.FILES), max_new_calls=7, per_person=1, decision="approved",
                        pins={"review":batch.digest(b"review")})

    def check(self, doc, review=b"review"):
        raw = json.dumps(doc).encode()
        with patch.object(batch,"RELEASE_SHA",batch.digest(raw)):
            return batch.release({batch.RELEASE:raw,"review":review}.__getitem__)

    def test_no_implicit_or_broader_release(self):
        self.assertEqual(self.check(self.doc),self.doc)
        for change in (dict(decision="held"),dict(carry="other"),dict(per_person=True),
                       dict(max_new_calls=8),dict(derived=list(batch.FILES)[:-1]),
                       dict(new_portraits=list(batch.PEOPLE[:7]))):
            with self.assertRaises(ValueError):
                self.check(dict(self.doc,**change))
        with self.assertRaises(ValueError):
            self.check(self.doc,b"changed")
        with self.assertRaises(ValueError):
            batch.release({}.__getitem__)

    def test_only_ordered_successor_with_approved_stages(self):
        with patch.object(batch,"release",return_value=self.doc):
            for person in batch.PEOPLE[1:]:
                route=packet.approved_storage(batch.SCOPE,self.rows,self.base,person)
                self.assertEqual(route["key"],f"people/individuals/{person}/{batch.STAGES[person]}/v001/original.png")
            with self.assertRaises(ValueError):
                packet.admit(batch.SCOPE,self.rows,self.base,batch.PEOPLE[0])
            if not (self.base/"charges"/(batch.PEOPLE[1]+".json")).exists():
                with self.assertRaises(ValueError):
                    packet.admit(batch.SCOPE,self.rows,self.base,batch.PEOPLE[2])
                self.assertEqual(packet.admit(batch.SCOPE,self.rows,self.base,batch.PEOPLE[1])["stage_id"],"adult")

    def test_carry_decision_and_receipt(self):
        decision = json.loads((Path(batch.KEYS)/"owner-decisions.json").read_bytes())["decisions"][0]
        self.assertEqual(decision["person_id"],batch.PEOPLE[0])
        self.assertEqual(decision["decision"],"owner_approved_likeness")
        self.assertEqual(packet.verify_saved(self.base,batch.PEOPLE[0]),decision["original"])

    def test_wrong_checkpoint_blocks_recovery(self):
        with patch.object(assembly.recovery,"recover") as recover, self.assertRaises(ValueError):
            assembly.assemble("0"*40)
        recover.assert_not_called()
