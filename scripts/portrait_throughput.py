"""Count unique, verified first candidates and revisions for the live hourly report."""
from datetime import datetime, timedelta, timezone
import hashlib
import json
from pathlib import Path
from zoneinfo import ZoneInfo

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
    for path in sorted(portraits.glob('*/receipts/*.json')):
        batch = path.parent.parent
        if not (root / 'docs/portrait-authorizations' / (batch.name + '.json')).is_file():
            raise ValueError(f'Missing finite authorization for {batch.name}')
        data = path.read_bytes()
        receipt = json.loads(data)
        person = receipt['person_id']
        charge = batch / 'charges' / (path.stem + '.json')
        if person != path.stem or person in entries or hashlib.sha256(charge.read_bytes()).hexdigest() != receipt['charge_sha256']:
            raise ValueError("Conflicting new-book receipt")
        entries[person] = dict(state='saved', saved_at=receipt['saved_at'], original=receipt['original'],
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
