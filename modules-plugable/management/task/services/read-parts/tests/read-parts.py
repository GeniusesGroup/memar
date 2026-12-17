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
old = import_module('modules-plugable.management.task.services.task_graph_types')
read_parts = import_module('modules-plugable.management.task.services.read-parts.read-parts')


class ReadParts(unittest.TestCase):
    def test_relation_identities_preserve_the_existing_values(self):
        from modules.identity.identifier.adopt import adopt_name
        issued = import_module('modules.management.task.edges.task.relation')._ISSUED
        base = 'memar://modules-plugable/management/task/relation/'
        self.assertEqual(old.PARENT, adopt_name(base + 'parent', issued))
        self.assertEqual(old.PARENT_OF, adopt_name(base + 'parent_of', issued))

    def test_a_parent_reads_its_parts_from_the_reverse_side(self):
        for layout in (graph_module.LAYOUT_COMPACT, graph_module.LAYOUT_PER_EDGE):
            with self.subTest(layout=layout):
                graph = memory_module.Volatile().open_legacy_graph(layout)
                parent, child, other = fresh(), fresh(), fresh()
                graph.put_edge(graph_module.Graph_PutEdge(layout, child, old.PARENT, parent, old.PARENT_OF, b''))
                self.assertEqual(read_parts.read(graph, parent), (child,))
                self.assertEqual(read_parts.read(graph, other), ())

    def test_an_unavailable_graph_is_not_an_empty_result(self):
        class Failed:
            def list_sides(self, query):
                return graph_module.Unavailable(None)
        self.assertIsInstance(read_parts.read(Failed(), fresh()), graph_module.Unavailable)


if __name__ == '__main__':
    unittest.main(verbosity=2)
