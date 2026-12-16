import copy
import json
from pathlib import Path
import unittest

from scripts.identity_claims import REGISTRY, load_sources, snapshot, validate


class IdentityClaimsTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        root = Path(__file__).resolve().parents[1]
        cls.data = json.loads((root / REGISTRY / 'identity-claims-v1.json').read_text())
        cls.passages, cls.people = load_sources(root)

    def test_examples(self):
        validate(self.data, self.passages, self.people)
        results = {c['id']: c['relation'] for c in self.data['claims']}
        self.assertEqual(results['identity-oshea'], 'same')
        self.assertEqual(results['identity-hur-king-of-midian'], 'distinct')
        self.assertEqual(results['identity-ethiopian-wife'], 'unresolved')

    def test_bad_inputs(self):
        for change in ('reverse', 'duplicate', 'unknown endpoint', 'bad locator'):
            with self.subTest(change=change):
                data = copy.deepcopy(self.data)
                claim = data['claims'][0]
                if change == 'reverse':
                    claim['pair'].reverse()
                elif change == 'duplicate':
                    data['claims'].append(dict(claim, id='another-id'))
                elif change == 'unknown endpoint':
                    claim['pair'][1] = 'person:missing'
                else:
                    claim['evidence'][0]['locator'] = 'Ex 99:1'
                with self.assertRaises(ValueError):
                    validate(data, self.passages, self.people)

    def test_cutoff_and_external_evidence(self):
        early = snapshot(self.data, self.passages, 'Ex 40:38')
        self.assertFalse(early['claims'])
        self.assertFalse(early['occurrences'])
        data = copy.deepcopy(self.data)
        claim = data['claims'][0]
        claim['evidence'].append(dict(kind='tradition', stance='context', role='context',
                                       locator='Test fixture, section 1', provenance='Synthetic witness',
                                       available_from='De 32:44', assessment_basis=False))
        for cutoff, external, visible in [('Nu 13:16', True, False), ('De 32:44', False, False),
                                           ('De 32:44', True, True)]:
            exported = snapshot(data, self.passages, cutoff, external)['claims']
            found = next(c for c in exported if c['id'] == claim['id'])
            self.assertEqual(any(e['kind'] == 'tradition' for e in found['evidence']), visible)
        claim['evidence'][-1]['assessment_basis'] = True
        claim['first_supported'] = 'De 32:44'
        validate(data, self.passages, self.people)
        self.assertNotIn(claim['id'], [c['id'] for c in snapshot(data, self.passages, 'De 32:44')['claims']])

    def test_future_person_and_untyped_text_rejected(self):
        data = copy.deepcopy(self.data)
        c = data['claims'][0]
        c['pair'] = ['person:adam', 'person:joshua']
        c['first_supported'] = 'Ge 46:17'
        with self.assertRaisesRegex(ValueError, 'premature person'):
            validate(data, self.passages, self.people)
        for obj in (self.data, self.data['claims'][0], self.data['claims'][0]['evidence'][0]):
            obj['future_label'] = 'Unreviewed later name'
            try:
                with self.assertRaisesRegex(ValueError, 'unexpected field'):
                    validate(self.data, self.passages, self.people)
            finally:
                del obj['future_label']

    def test_numbers_name_forms(self):
        for cutoff, present, absent in [
            ('Ex 6:23', set(), {'identity-nahshon', 'identity-reuel-father-of-eliasaph'}),
            ('Nu 1:7', {'identity-nahshon'}, {'identity-reuel-father-of-eliasaph'}),
            ('Nu 2:14', {'identity-nahshon', 'identity-reuel-father-of-eliasaph'}, set()),
        ]:
            ids = {c['id'] for c in snapshot(self.data, self.passages, cutoff)['claims']}
            self.assertTrue(present <= ids)
            self.assertTrue(absent.isdisjoint(ids))
        reuel = next(c for c in self.data['claims'] if c['id'] == 'identity-reuel-father-of-eliasaph')
        self.assertEqual(reuel['pair'][1], 'person:deuel-father-of-eliasaph')
        self.assertEqual(reuel['relation'], 'same')
