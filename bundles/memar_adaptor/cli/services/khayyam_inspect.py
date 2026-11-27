# For license and copyright information please see the LEGAL file in the code repository

from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path


def describe(verbs):
    parser = verbs.add_parser('khayyam-inspect', help='inspect one Khayyam declaration at an exact source snapshot',
                              description='Inspect a bound name using explicit source snapshots and address routes. Returns declaration evidence with source identity and bounded resolution reach.')
    parser.add_argument('--request', required=True,
                        help='JSON object: uri, zero-based UTF-16 position, documents [{uri,text,version?}], routes [{from,address,to}], expectedVersion?')
    return run


def run(args):
    entry = Path(__file__).with_name('khayyam-inspect.ts')
    try:
        result = subprocess.run(['node', str(entry)], input=args.request, encoding='utf-8',
                                capture_output=True, timeout=10)
    except (OSError, subprocess.TimeoutExpired) as refused:
        print(json.dumps({'error': {'type': 'Inspection_Request_Refused', 'reason': str(refused)}}), file=sys.stderr)
        return 1
    sys.stdout.write(result.stdout)
    sys.stderr.write(result.stderr)
    return result.returncode
