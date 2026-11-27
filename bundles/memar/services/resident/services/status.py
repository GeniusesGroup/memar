#!/usr/bin/env python3
# For license and copyright information please see the LEGAL file in the code repository

"""resident/services/status.py — `memar resident_status`: whether the resident process runs, and how many calls it has answered."""
from __future__ import annotations
import argparse
import sys
from pathlib import Path
from machine.resident import ask, folder, state_of
from importlib import import_module
_m_memar_location = import_module('bundles.memar.services.location.memar_location')
COMMAND = 'status'

def describe(verbs):
    verbs.add_parser(COMMAND, help='say whether the resident process runs', description="Print the resident process's id, port and the number of calls it has answered; exit 1 when none runs.")
    return run

def run(args: argparse.Namespace) -> int:
    context = getattr(args, 'context', None)
    top = (_m_memar_location.workspace_location(_m_memar_location.URI_Path('')) if context is None else
           _m_memar_location.workspace_location(_m_memar_location.URI_Path(''), context.cwd, environ=context.env))
    stdout = sys.stdout if context is None else context.stdout
    stderr = sys.stderr if context is None else context.stderr
    answer = ask(top, {'ping': True})
    if answer is None:
        print('memar: no resident process is running.', file=stderr)
        return 1
    state = state_of(top) or {}
    print(f"running: pid {answer.get('pid')}, port {state.get('port')}, {answer.get('calls')} calls answered, {answer.get('workers')} request processes, state in {folder(top)}", file=stdout)
    return 0
