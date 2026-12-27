"""Validate registry identity claims and export a passage-limited snapshot."""
import argparse
import json
import re
from pathlib import Path

if __package__:
    from .portrait_targets import REGISTRY, targets
else:
    from portrait_targets import REGISTRY, targets

KINDS = {'scripture', 'historical_writing', 'archaeology', 'tradition', 'inference'}


def require(condition, message):
    if not condition:
        raise ValueError(message)


def load_sources(root):
    # Line order in the pinned canon gives a total order even within a chapter.
    lines = (root / 'source/data/TEXT-PCE.txt').read_text(encoding='cp1252').splitlines()
    passages = {}
    for line in lines:
        parts = line.split(' ', 2)
        if len(parts) == 3 and ':' in parts[1]:
            passages[' '.join(parts[:2])] = (len(passages), parts[2])
    people = {}
    books = {row['name']: row['code'] for row in targets(root)}
    for path in (root / REGISTRY).glob('*-v1.json'):
        book = json.loads(path.read_text())
        for key, person in book.get('people', {}).items():
            if 'book' not in book:
                continue
            anchors = person.get('anchors', [person.get('anchor', '')])
            for anchor in anchors:
                match = re.match(r'(?:(.+?) )?(\d+:\d+)', anchor)
                if match:
                    code = books.get(match[1] or book['book'])
                    ref = f'{code} {match[2]}'
                    if ref in passages:
                        people[key] = min(people.get(key, len(passages)), passages[ref][0])
    return passages, people


def check_shape(value, schema):
    # The v1 schema uses a deliberately small subset of Draft 2020-12.
    # Reject an unknown field at any level before including free text in a snapshot.
    if 'const' in schema:
        require(type(value) is type(schema['const']) and value == schema['const'], 'invalid schema version')
    if 'enum' in schema:
        require(value in schema['enum'], 'invalid enumeration')
    kind = schema.get('type')
    if kind == 'object':
        require(isinstance(value, dict), 'expected object')
        require(set(schema.get('required', [])) <= value.keys(), 'missing required field')
        for key, child in value.items():
            shape = schema.get('properties', {}).get(key, schema.get('additionalProperties'))
            require(isinstance(shape, dict), f'unexpected field {key}')
            check_shape(child, shape)
    elif kind == 'array':
        require(isinstance(value, list) and schema.get('minItems', 0) <= len(value) <= schema.get('maxItems', len(value)), 'invalid array')
        for child in value:
            check_shape(child, schema['items'])
    elif kind == 'string':
        require(isinstance(value, str) and value.strip(), 'expected nonempty text')
    elif kind == 'boolean':
        require(isinstance(value, bool), 'expected boolean')


def validate(data, passages, people):
    schema_path = Path(__file__).resolve().parents[1] / REGISTRY / 'identity-claims-v1.schema.json'
    check_shape(data, json.loads(schema_path.read_text()))
    occurrences = data['occurrences']
    for key, item in occurrences.items():
        ref = item['passage']
        prefix = 'occ:' + ref.lower().replace(' ', '-').replace(':', '-') + '-'
        require(key.startswith(prefix) and len(key) > len(prefix), 'invalid occurrence ID')
        require(ref in passages and item['wording'].strip() and item['wording'] in passages[ref][1], 'unverified wording')
        if 'person_id' in item:
            person = item['person_id']
            require(person in people, 'unknown occurrence person')
            require(people[person] <= passages[ref][0], 'occurrence predates person')
    ids, pairs = set(), set()
    for claim in data['claims']:
        pair = claim['pair']
        require(len(pair) == 2 and pair[0] < pair[1] and tuple(pair) not in pairs, 'duplicate or noncanonical pair')
        pairs.add(tuple(pair))
        require(claim['id'].strip() and claim['id'] not in ids, 'duplicate or empty claim ID')
        ids.add(claim['id'])
        first = claim['first_supported']
        require(first in passages, 'unknown first-supported passage')
        for key in pair:
            if key.startswith('witness:'):
                parts = key.split(':')
                require(len(parts) == 3 and all(re.fullmatch(r'[a-z0-9]+(?:-[a-z0-9]+)*', p) for p in parts[1:]), 'invalid witness endpoint')
                require(any(e.get('witness_id') == parts[1] and e['kind'] != 'scripture'
                            and e['assessment_basis'] and e.get('date') and e.get('url', '').startswith('https://')
                            for e in claim['evidence']), 'missing external witness basis')
                require('scope' in claim, 'missing claim scope')
                continue
            require(key in occurrences or (key.startswith('person:') and key[7:] in people), 'unknown endpoint')
            if key in occurrences:
                require(passages[occurrences[key]['passage']][0] <= passages[first][0], 'premature occurrence')
            else:
                require(people[key[7:]] <= passages[first][0], 'premature person')
        require(any(e['assessment_basis'] for e in claim['evidence']), 'missing assessment basis')
        require(claim['relation'] in {'same','distinct','unresolved'}, 'unknown relation')
        require(claim['confidence'] in {'high','moderate','low','undetermined'} and claim['rationale'].strip(), 'missing assessment')
        require(claim['evidence'], 'missing evidence')
        for item in claim['evidence']:
            require(item['kind'] in KINDS and item['stance'] in {'supports','opposes','context'}, 'invalid evidence')
            require(item['role'] in {'context','identifying'} and item['locator'].strip() and item['provenance'].strip(), 'missing locator or provenance')
            ref = item['available_from']
            require(ref in passages, 'unknown evidence cutoff')
            if item['assessment_basis']:
                require(passages[ref][0] <= passages[first][0], 'basis postdates assessment')
            if item['kind'] == 'scripture':
                require(item['locator'] in passages and passages[item['locator']][0] <= passages[ref][0], 'invalid Scripture locator or cutoff')


def snapshot(data, passages, cutoff, include_external=False):
    limit = passages[cutoff][0]
    claims = []
    for claim in data['claims']:
        if passages[claim['first_supported']][0] > limit:
            continue
        visible = [e for e in claim['evidence'] if passages[e['available_from']][0] <= limit
                   and (include_external or e['kind'] == 'scripture')]
        if all(e in visible for e in claim['evidence'] if e['assessment_basis']):
            claims.append(dict(claim, evidence=visible))
    used = {key for c in claims for key in c['pair']}
    return dict(schema_version=1, claims=claims, occurrences={k:v for k,v in data['occurrences'].items() if k in used})


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root', type=Path, default=Path('.'))
    parser.add_argument('--cutoff', help='Exact source verse, e.g. "Nu 13:16"')
    parser.add_argument('--include-external', action='store_true')
    args = parser.parse_args()
    data = json.loads((args.root / REGISTRY / 'identity-claims-v1.json').read_text())
    passages, people = load_sources(args.root)
    validate(data, passages, people)
    if args.cutoff:
        print(json.dumps(snapshot(data, passages, args.cutoff, args.include_external), indent=2))
    else:
        print(f"Validated {len(data['claims'])} identity claims")
