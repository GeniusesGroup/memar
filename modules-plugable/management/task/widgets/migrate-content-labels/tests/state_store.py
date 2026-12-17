#!/usr/bin/env python3
# For license and copyright information please see the LEGAL file in the code repository

from __future__ import annotations

import sys
import unittest
from importlib import import_module
from pathlib import Path

TOP = next(path for path in Path(__file__).resolve().parents
           if (path / "modules-plugable").is_dir() and (path / "bundles").is_dir())
sys.path[:0] = [str(TOP / "bundles" / "memar" / "services"), str(TOP / "bundles" / "memar"), str(TOP)]
sys.dont_write_bytecode = True
BUDGET_SECONDS = 10

_graph_module = import_module("modules-plugable.math.graph.graph")
_store = import_module("modules.computer.memory.volatile.volatile")
_identifiers = import_module("modules.identity.identifier.spelling")
_m_state = import_module("modules-plugable.management.task.widgets.migrate-content-labels.migration_state")
Graph_PutEdge = _graph_module.Graph_PutEdge
LAYOUT_COMPACT = _graph_module.LAYOUT_COMPACT
StateStore = _m_state.MigrationStateStore


class MigrationState(unittest.TestCase):

    def setUp(self):
        self.graph = _store.Volatile().open_legacy_graph(LAYOUT_COMPACT)
        self.state = StateStore(self.graph)

    def test_round_trips_durable_phase_and_cursors_in_graph_store(self):
        self.state.write({
            "version": "plan-labels-v1",
            "phase": "verify",
            "cursor": "",
            "verify_cursor": "task-2",
            "graph_state": "state-token",
            "visited": 12,
            "converted": 4,
            "verified": False,
            "accepted": False,
            "failures": "",
        })
        held = self.state.read()
        self.assertEqual(held["phase"], "verify")
        self.assertEqual(held["verify_cursor"], "task-2")
        self.assertEqual(held["visited"], 12)

    def test_state_edge_is_excluded_from_graph_fingerprint(self):
        before = self.state.fingerprint()
        self.state.write({"version": "plan-labels-v1", "phase": "convert", "cursor": "task"})
        self.assertEqual(self.state.fingerprint(), before)

    def test_other_graph_edges_change_fingerprint(self):
        before = self.state.fingerprint()
        self.graph.put_edge(Graph_PutEdge(
            LAYOUT_COMPACT, _identifiers.fresh(), _identifiers.fresh(), _identifiers.fresh(),
        ))
        self.assertNotEqual(self.state.fingerprint(), before)


if __name__ == "__main__":
    unittest.main()
