#!/usr/bin/env python3
# For license and copyright information please see the LEGAL file in the code repository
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
store_module = import_module('modules.math.graph._entries')
relations = import_module('modules.management.task.edges.task.relation')
writer = import_module('modules-plugable.management.task.services.write-block.write-block')


class WriteBlock(unittest.TestCase):
    def test_writes_both_sides(self):
        for layout in (graph_module.LAYOUT_COMPACT, graph_module.LAYOUT_PER_EDGE):
            with self.subTest(layout=layout):
                graph = memory_module.Volatile().open_legacy_graph(layout)
                blocker, blocked = fresh(), fresh()
                self.assertIsInstance(writer.write(graph, blocker, blocked), bytes)
                forward = graph.list_sides(graph_module.Graph_ListSidesQuery(blocker, relations.BLOCKS))
                reverse = graph.list_sides(graph_module.Graph_ListSidesQuery(blocked, relations.BLOCKED_BY))
                self.assertEqual(tuple(side.To for side in forward), (blocked,))
                self.assertEqual(tuple(side.To for side in reverse), (blocker,))

    def test_graph_failure_is_returned(self):
        class Failed:
            layout = graph_module.LAYOUT_COMPACT
            def put_edge(self, edge):
                return store_module.Unavailable(None)
        self.assertIsInstance(writer.write(Failed(), fresh(), fresh()), store_module.Unavailable)


if __name__ == '__main__':
    unittest.main(verbosity=2)
