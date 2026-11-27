# For license and copyright information please see the LEGAL file in the code repository

from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path


def describe(verbs):
    parser = verbs.add_parser('khayyam-validate', help='validate proposed Khayyam source without saving it',
                              description='Apply the existing Khayyam readers and gate to exact virtual snapshots. Reports diagnostics, source identities and unsupported analyses; never certifies type safety or execution.')
    parser.add_argument('--request', required=True,
                        help='JSON object: proposal {uri,version?,wholeText? OR change:{base:{uri,hash,version?},edits:[{range:{start:{line,character},end:{line,character}},text}]}}, documents [{uri,text,version?}], routes [{from,address,to}]. Changes use sequential zero-based UTF-16 half-open ranges and an exact held base.')
    return run


def run(args):
    entry = Path(__file__).with_name('khayyam-validate.ts')
    try:
        result = subprocess.run(['node', str(entry)], input=args.request, encoding='utf-8',
                                capture_output=True, timeout=10)
    except (OSError, subprocess.TimeoutExpired) as refused:
        print(json.dumps({'error': {'type': 'Validation_Request_Refused', 'reason': str(refused)}}), file=sys.stderr)
        return 1
    sys.stdout.write(result.stdout)
    sys.stderr.write(result.stderr)
    return result.returncode
