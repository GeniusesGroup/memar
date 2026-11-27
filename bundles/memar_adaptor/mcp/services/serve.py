#!/usr/bin/env python3
# For license and copyright information please see the LEGAL file in the code repository

from __future__ import annotations

import os
import sys
from importlib import import_module

COMMAND = 'serve'


def describe(verbs):
    verbs.add_parser(COMMAND, help='relay the MCP stdio connection through the resident server', description='Read JSON-RPC messages from standard input and forward each to the shared resident server. This bridge starts no execution worker.')
    return run


def run(args) -> int:
    handler = import_module('bundles.memar_adaptor.mcp.handler')
    incoming, outgoing = sys.stdin.buffer, sys.stdout.buffer
    for raw in iter(incoming.readline, b''):
        if not raw.strip():
            continue
        call = {
            'relay': raw.rstrip(b'\r\n').decode('utf-8', errors='replace'),
            'cwd': os.getcwd(),
            'env': dict(os.environ),
            'stdin': '',
        }
        response = handler.answer(call).get('line')
        if response is not None:
            outgoing.write(response.encode('utf-8') + b'\n')
            outgoing.flush()
    return 0
