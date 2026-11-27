#!/usr/bin/env python3
# For license and copyright information please see the LEGAL file in the code repository

"""resident/resident.py — `memar resident`: the one process that answers `memar` for the calls that find it.

The command's side is `machine/resident.py` (it asks, starts and falls back); the verbs here are the process
itself and what a person does to it. Its sub-verbs are in `services/`.
"""
from __future__ import annotations
import argparse
COMMAND = 'resident'

def describe(verbs):
    verbs.add_parser(COMMAND, help='the resident process that answers `memar` calls without starting Memar again', description='The resident process: Memar loaded once, answering CLI and MCP calls from local listeners.\nHandlers execute in the resident, share its imported modules and caches, and receive request-owned context. Dispatch does not change process-wide cwd, environment or standard streams.\nThe resident stays warm by default (`MEMAR_SERVER_IDLE=-1`) and can be stopped with `memar resident_stop`.', formatter_class=argparse.RawDescriptionHelpFormatter)
    return None
