"""Count unique, verified first candidates and revisions for the live hourly report."""
from datetime import datetime, timedelta, timezone
import hashlib
import json
from pathlib import Path
from zoneinfo import ZoneInfo

from numbers_packet import RECOVERY_SCOPE, RECOVERY_CHARGES, REPLACEMENT_SCOPE, REPLACEMENT_AUTH_BLOB
from new_book_portraits import blob

ROOT = Path(__file__).resolve().parents[1]


def check_pin(root, pin):
    path = root / pin['path']
    if path != path.resolve() or not path.is_relative_to(root):
        raise ValueError("Unexpected path")
    with path.open('rb') as src:
        if path.stat().st_size != pin['bytes'] or hashlib.file_digest(src, 'sha256').hexdigest() != pin['sha256']:
            raise ValueError("Receipt or original differs from ledger")
    return path


def report(root, at):
    cutoff = at - timedelta(hours=24)
    midnight = at.astimezone(ZoneInfo('America/Boise')).replace(hour=0, minute=0, second=0, microsecond=0)
    entries = json.loads((root/'production/portraits/ledger.json').read_bytes())['assignments']
    portraits = root / 'production/portraits'
    replacement = portraits / RECOVERY_SCOPE / 'replacements'
    receipt_paths = list(portraits.glob('*/receipts/*.json')) + list((replacement / 'receipts').glob('*.json'))
    for path in sorted(receipt_paths):
        batch = path.parent.parent
        source_scope = REPLACEMENT_SCOPE if batch == replacement else batch.name
        authorization = root / 'docs/portrait-authorizations' / (source_scope + '.json')
        if not authorization.is_file():
            raise ValueError(f'Missing finite authorization for {batch.name}')
        data = path.read_bytes()
        receipt = json.loads(data)
        person = receipt['person_id']
        charge = batch / 'charges' / (path.stem + '.json')
        entry = person
        if batch == replacement:
            entry = f'{REPLACEMENT_SCOPE}-{person}-v1'
            charged = json.loads(charge.read_bytes())
            initial = batch.parent / 'charges' / (person + '.json')
            if (person not in RECOVERY_CHARGES or blob(authorization.read_bytes()) != REPLACEMENT_AUTH_BLOB
                    or hashlib.sha256(initial.read_bytes()).hexdigest() != RECOVERY_CHARGES[person]
                    or charged['replacement_authorization_blob'] != REPLACEMENT_AUTH_BLOB
                    or charged['replaces_charge_sha256'] != RECOVERY_CHARGES[person]
                    or charged['replaces_dispatch_id'] != f'{RECOVERY_SCOPE}-{person}-v1'
                    or charged['scope'] != REPLACEMENT_SCOPE
                    or Path(receipt['original']['path']).parent != (replacement / 'originals').relative_to(root)
                    or Path(receipt['original']['path']).stem != person
                    or charged['dispatch_id'] != entry or receipt['dispatch_id'] != entry):
                raise ValueError('Invalid replacement receipt')
        if person != path.stem or entry in entries or hashlib.sha256(charge.read_bytes()).hexdigest() != receipt['charge_sha256']:
            raise ValueError("Conflicting new-book receipt")
        entries[entry] = dict(person_id=person, state='saved', saved_at=receipt['saved_at'], original=receipt['original'],
                               receipt=dict(path=str(path.relative_to(root)), bytes=len(data), sha256=hashlib.sha256(data).hexdigest()))
    counts = {'last_hour': 0, 'last_6_hours': 0, 'today_boise': 0, 'last_24_hours': 0}
    hashes = set()
    identities = set()
    for person, row in entries.items():
        if row['state'] != 'saved' or not row.get('saved_at'):
            continue
        saved = datetime.fromisoformat(row['saved_at'])
        if saved.tzinfo is None:
            raise ValueError("Missing timezone in ledger")
        if saved > at or saved < min(cutoff, midnight):
            continue
        receipt = json.loads(check_pin(root, row['receipt']).read_bytes())
        check_pin(root, row['original'])
        if row['original'] != receipt['original'] or row['original']['sha256'] in hashes:
            raise ValueError("Duplicate or inconsistent original")
        hashes.add(row['original']['sha256'])
        counts['today_boise'] += saved >= midnight
        if saved > cutoff:
            counts['last_24_hours'] += 1
            counts['last_6_hours'] += saved > at-timedelta(hours=6)
            counts['last_hour'] += saved > at-timedelta(hours=1)
            identities.add(row.get('person_id', person))
    return dict(as_of=at.isoformat(), originals=counts, distinct_identities_last_24_hours=len(identities))


if __name__ == '__main__':
    print(json.dumps(report(ROOT, datetime.now(timezone.utc)), indent=2))
