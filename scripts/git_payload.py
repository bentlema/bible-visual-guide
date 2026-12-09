#!/usr/bin/env python3
"""Export exact committed Git blobs for the connected GitHub publisher."""
import argparse
import base64
import json
from pathlib import Path
import re
import subprocess

ROOT = Path(__file__).resolve().parents[1]


def git(*args):
    return subprocess.check_output(['git', '-C', str(ROOT), *args])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest='command', required=True)
    plan = sub.add_parser('plan')
    plan.add_argument('--base')
    blob = sub.add_parser('blob')
    blob.add_argument('sha')
    blob.add_argument('--offset', type=int, default=0)
    blob.add_argument('--length', type=int)
    args = parser.parse_args()
    if args.command == 'blob':
        if not re.fullmatch(r'[0-9a-f]{40}', args.sha):
            parser.error('Expected a full Git blob SHA')
        if args.offset < 0 or (args.length is not None and args.length < 1):
            parser.error('Invalid base64 chunk bounds')
        encoded = base64.b64encode(git('cat-file', 'blob', args.sha)).decode('ascii')
        end = None if args.length is None else args.offset + args.length
        print(encoded[args.offset:end])
        return
    changed = None
    if args.base:
        if not re.fullmatch(r'[0-9a-f]{40}', args.base):
            parser.error('Expected a full base commit SHA')
        changed = set(git('diff', '--name-only', '-z', args.base, 'HEAD').decode().split('\0'))
    entries = []
    for line in git('ls-tree', '-rlz', 'HEAD').decode().split('\0'):
        if not line:
            continue
        meta, path = line.split('\t', 1)
        mode, kind, sha, size = meta.split()
        if changed is not None and path not in changed:
            continue
        if kind != 'blob' or mode not in {'100644', '100755'}:
            parser.error('Only regular tracked files are supported')
        entries.append({'path': path, 'mode': mode, 'type': kind, 'sha': sha, 'bytes': int(size)})
    if changed is not None:
        current = {e['path'] for e in entries}
        for path in sorted(changed - current - {''}):
            entries.append({'path': path, 'mode': '100644', 'type': 'blob', 'sha': None, 'bytes': 0})
    print(json.dumps({'head': git('rev-parse', 'HEAD').decode().strip(),
                      'tree': git('rev-parse', 'HEAD^{tree}').decode().strip(), 'entries': entries}))


if __name__ == '__main__':
    main()
