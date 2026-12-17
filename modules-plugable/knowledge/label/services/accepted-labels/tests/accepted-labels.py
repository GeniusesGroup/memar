#!/usr/bin/env python3
# For license and copyright information please see the LEGAL file in the code repository
from __future__ import annotations
from modules.identity.identifier.spelling import fresh
import sys
import unittest
from importlib import import_module
from pathlib import Path

BUDGET_SECONDS = 20
TOP = next(p for p in Path(__file__).resolve().parents if (p / 'modules-plugable').is_dir() and (p / 'bundles').is_dir())
sys.path.insert(0, str(TOP / 'bundles' / 'memar' / 'services'))
sys.path.insert(1, str(TOP))

graph_module = import_module('modules-plugable.math.graph.graph')
memory_module = import_module('modules.computer.memory.volatile.volatile')
graph_errors = import_module('modules-plugable.knowledge.label.services.graph_errors')
accepted = import_module('modules-plugable.knowledge.label.services.accepted-labels.accepted-labels')
put_type_is = import_module('modules.math.type.services.put-type-is.put_type_is').put_type_is


class AcceptedLabels(unittest.TestCase):
    def setUp(self):
        self.graph = memory_module.Volatile().open_legacy_graph(graph_module.LAYOUT_COMPACT)
        self.subject = fresh()
        self.other = fresh()
        self.label = fresh()
        self.module = fresh()
        self.second_module = fresh()

    def test_reads_the_reverse_side_for_the_subject_only(self):
        second = fresh()
        for label in (self.label, second):
            edge = graph_module.Graph_PutEdge(graph_module.LAYOUT_COMPACT, label, accepted.LABEL_ALLOWED_IN, self.subject, accepted.ALLOWED_LABEL_IS, b'')
            self.graph.put_edge(edge)
        self.assertEqual(set(accepted.read(self.graph, self.subject)), {self.label, second})
        self.assertEqual(accepted.read(self.graph, self.other), ())

    def test_absent_relation_returns_no_labels(self):
        self.assertEqual(accepted.read(self.graph, self.subject), ())

    def test_duplicate_policy_edges_return_one_label(self):
        allow = import_module('modules-plugable.knowledge.label.services.allow-label.allow-label').allow
        allow(self.graph, self.label, self.subject)
        allow(self.graph, self.label, self.subject)
        self.assertEqual(accepted.read(self.graph, self.subject), (self.label,))

    def test_module_policy_is_inherited_through_type_is(self):
        put_type_is(self.graph, self.subject, self.module)
        allow = import_module('modules-plugable.knowledge.label.services.allow-label.allow-label').allow
        allow(self.graph, self.label, self.module)
        self.assertEqual(accepted.read(self.graph, self.subject), (self.label,))

    def test_direct_and_all_module_policies_are_unioned_once(self):
        direct = fresh()
        second = fresh()
        put_type_is(self.graph, self.subject, self.module)
        put_type_is(self.graph, self.subject, self.second_module)
        allow = import_module('modules-plugable.knowledge.label.services.allow-label.allow-label').allow
        allow(self.graph, self.label, self.module)
        allow(self.graph, second, self.second_module)
        allow(self.graph, direct, self.subject)
        self.assertEqual(set(accepted.read(self.graph, self.subject)), {self.label, second, direct})

    def test_unavailable_graph_is_not_reported_as_an_empty_set(self):
        class UnavailableGraph:
            def list_sides(self, query):
                return graph_module.Unavailable(None)
        with self.assertRaises(graph_errors.GraphLabel_Error_Refused):
            accepted.read(UnavailableGraph(), self.subject)


if __name__ == '__main__':
    unittest.main(verbosity=2)
