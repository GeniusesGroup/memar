#!/usr/bin/env python3
# For license and copyright information please see the LEGAL file in the code repository

"""machine/console.py — how a script in this folder reports and stops.

One place, so that every step line looks like every other step line, and so
that a failure is reported as a message rather than as a traceback a person
has to read bottom-up. Nothing here decides anything.
"""
from __future__ import annotations
import sys
from typing import NoReturn

def use_utf8_stdio() -> None:
    """Print non-ASCII without crashing a console that is not UTF-8."""
    for stream in (sys.stdout, sys.stderr):
        reconfigure = getattr(stream, 'reconfigure', None)
        if reconfigure is not None:
            reconfigure(encoding='utf-8', errors='replace')

def step(message: str, *, file=None) -> None:
    print(f'==> {message}', file=file)

def note(message: str, *, file=None) -> None:
    print(f'    {message}', file=file)

CALLER_ENV = 'MEMAR_CALLER'
MCP_CALLER = 'mcp'

def called_through_mcp() -> bool:
    """True while a verb runs for an agent that reached Memar through its MCP tools, whose tool list already holds each command's help."""
    import os
    return os.environ.get(CALLER_ENV) == MCP_CALLER

def fail(message: str, *, file=None) -> NoReturn:
    if file is not None:
        print(f'error: {message}', file=file)
        raise SystemExit(1)
    sys.exit(f'error: {message}')
