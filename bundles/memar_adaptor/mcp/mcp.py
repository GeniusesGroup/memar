#!/usr/bin/env python3
# For license and copyright information please see the LEGAL file in the code repository

"""mcp/mcp.py — `memar mcp`: Memar's verbs reached as MCP tools over the resident's HTTP endpoint.

This is the MCP face of `bundles/memar_adaptor/cli`, the guest adapter the owner chose on
2026-10-18. Agent apps connect to the resident gateway; they do not start a
stdio bridge per connection. It maps tools only: no resources and no prompts.
Tool calls become a Server_Call for the resident handler; the server does not see argv.

What it serves is generated from the command line the services declare, so it adds no verb of its
own to what an agent can do. Its sub-verbs are in `services/`; files whose names begin with `_`
are its parts, which the router does not route to.
"""
from __future__ import annotations
import argparse
COMMAND = 'mcp'

def describe(verbs):
    verbs.add_parser(COMMAND, help="reach Memar's verbs as MCP tools through the resident server", description="Memar's verbs as the tools of a Model Context Protocol server, one tool per verb,\neach answering exactly what the verb prints. Agent apps connect to the resident's\nloopback HTTP endpoint; `memar memar_install` registers it in supported apps.", formatter_class=argparse.RawDescriptionHelpFormatter)
    return None
