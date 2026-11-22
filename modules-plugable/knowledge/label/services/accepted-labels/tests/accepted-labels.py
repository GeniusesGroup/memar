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
store_module = import_module('modules.computer.memory.store.protocol.store')
graph_errors = import_module('modules-plugable.knowledge.label.services.graph_errors')
accepted = import_module('modules-plugable.knowledge.label.services.accepted-labels.accepted-labels')


class AcceptedLabels(unittest.TestCase):
    def setUp(self):
        self.graph = graph_module.Graph_Store(memory_module.Volatile(), graph_module.LAYOUT_COMPACT)
        self.subject = uuid.uuid4().bytes
        self.other = uuid.uuid4().bytes
        self.label = uuid.uuid4().bytes

    def test_reads_the_reverse_side_for_the_subject_only(self):
        second = uuid.uuid4().bytes
        for label in (self.label, second):
            edge = graph_module.Graph_PutEdge(graph_module.LAYOUT_COMPACT, label, accepted.LABEL_ALLOWED_IN, self.subject, accepted.ALLOWED_LABEL_IS, b'')
            self.graph.put_edge(edge)
        self.assertEqual(set(accepted.read(self.graph, self.subject)), {self.label, second})
        self.assertEqual(accepted.read(self.graph, self.other), ())

    def test_absent_relation_returns_no_labels(self):
        self.assertEqual(accepted.read(self.graph, self.subject), ())

    def test_unavailable_graph_is_not_reported_as_an_empty_set(self):
        class UnavailableGraph:
            def list_sides(self, query):
                return store_module.Unavailable(None)
        with self.assertRaises(graph_errors.GraphLabel_Error_Refused):
            accepted.read(UnavailableGraph(), self.subject)


if __name__ == '__main__':
    unittest.main(verbosity=2)
