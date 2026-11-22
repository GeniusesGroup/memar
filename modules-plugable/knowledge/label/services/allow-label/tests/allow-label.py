#!/usr/bin/env python3
# For license and copyright information please see the LEGAL file in the code repository
from __future__ import annotations
import sys
import unittest
import uuid
from importlib import import_module
from pathlib import Path

BUDGET_SECONDS = 20
TOP = next(p for p in Path(__file__).resolve().parents if (p / 'modules-plugable').is_dir() and (p / 'bundles').is_dir())
sys.path.insert(0, str(TOP / 'bundles' / 'memar' / 'services'))
sys.path.insert(1, str(TOP))

graph_module = import_module('modules-plugable.computer.memory.store.graph.graph')
memory_module = import_module('modules.computer.memory.volatile.volatile')
accepted = import_module('modules-plugable.knowledge.label.services.accepted-labels.accepted-labels')
allow = import_module('modules-plugable.knowledge.label.services.allow-label.allow-label')
store = import_module('modules.computer.memory.store.protocol.store')
errors = import_module('modules-plugable.knowledge.label.services.graph_errors')


class AllowLabel(unittest.TestCase):
    def test_allowing_a_label_is_visible_from_the_subject(self):
        graph = graph_module.Graph_Store(memory_module.Volatile(), graph_module.LAYOUT_COMPACT)
        subject, label = uuid.uuid4().bytes, uuid.uuid4().bytes
        allow.allow(graph, label, subject)
        self.assertEqual(accepted.read(graph, subject), (label,))

    def test_a_failed_graph_write_is_not_reported_as_success(self):
        class FailedGraph:
            layout = graph_module.LAYOUT_COMPACT
            def put_edge(self, edge):
                return store.Unavailable(None)
        with self.assertRaises(errors.GraphLabel_Error_Refused):
            allow.allow(FailedGraph(), uuid.uuid4().bytes, uuid.uuid4().bytes)


if __name__ == '__main__':
    unittest.main(verbosity=2)
