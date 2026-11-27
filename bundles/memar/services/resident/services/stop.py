#!/usr/bin/env python3
# For license and copyright information please see the LEGAL file in the code repository

"""resident/services/stop.py — `memar resident_stop`: ask the resident process to end."""
from __future__ import annotations
import argparse
import sys
from pathlib import Path
from machine.resident import ask
from importlib import import_module
_m_memar_location = import_module('bundles.memar.services.location.memar_location')
COMMAND = 'stop'

def describe(verbs):
    verbs.add_parser(COMMAND, help='ask the resident process to end', description='Ask the resident process for this request context to drain and end; the next ordinary CLI, MCP or HTTP ingress starts the resident again.')
    return run

def run(args: argparse.Namespace) -> int:
    context = getattr(args, 'context', None)
    top = (_m_memar_location.workspace_location(_m_memar_location.URI_Path('')) if context is None else
           _m_memar_location.workspace_location(_m_memar_location.URI_Path(''), context.cwd, environ=context.env))
    stdout = sys.stdout if context is None else context.stdout
    stderr = sys.stderr if context is None else context.stderr
    if ask(top, {'stop': True}) is None:
        print('memar: no resident process is running.', file=stderr)
        return 1
    print('memar: the resident process was asked to end.', file=stdout)
    return 0
