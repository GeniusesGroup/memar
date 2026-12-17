#!/usr/bin/env python3
# For license and copyright information please see the LEGAL file in the code repository
from __future__ import annotations
from modules.identity.identifier.spelling import fresh, parse
TIER = 'unit'
BUDGET_SECONDS = 30
import sys
import tempfile
import unittest
from importlib import import_module
from pathlib import Path
TESTS = Path(__file__).resolve().parent
TOP = next(p for p in TESTS.parents if (p / 'modules-plugable').is_dir() and (p / 'bundles').is_dir())
sys.path.insert(0, str(TOP / 'bundles' / 'memar' / 'services'))
sys.path.insert(1, str(TOP / 'bundles' / 'memar'))
sys.path.insert(2, str(TOP))
sys.dont_write_bytecode = True
suite_scratch = import_module('modules.process.test.services.test_scratch').suite_scratch
_m_files = import_module('bundles.memar_adaptor.fs.services.store_adapter.filesystem')
_m_volatile = import_module('modules.computer.memory.volatile.volatile')
_m_graph = import_module('modules-plugable.math.graph.graph')
_m_put = import_module('modules.identity.thing.services.put-supersedes.put_supersedes')
_m_sup = import_module('modules.identity.thing.labels.supersedes')
_m_by = import_module('modules.identity.thing.labels.superseded_by')
Conflict = _m_graph.Conflict
Volatile = _m_volatile.Volatile
Graph_Store = _m_graph.Graph_Store
LAYOUT_COMPACT = _m_graph.LAYOUT_COMPACT
Graph_ListSidesQuery = _m_graph.Graph_ListSidesQuery
SUPERSEDES = parse(_m_sup.Label_Supersedes.id)
SUPERSEDED_BY = parse(_m_by.Label_Superseded_By.id)


def _graph_files(case: unittest.TestCase):
    scratch = tempfile.TemporaryDirectory(dir=suite_scratch())
    case.addCleanup(scratch.cleanup)
    root = Path(scratch.name)
    project = root / 'project'
    memory = root / 'memory'
    project.mkdir()
    memory.mkdir()
    adapter = _m_files.Filesystem_Memory_Binding(str(project), memory_root=str(memory))
    case.addCleanup(adapter.close)
    return adapter.open_legacy_graph(None, LAYOUT_COMPACT)


class PutSupersedes(unittest.TestCase):

    def test_puts_both_sides_volatile(self) -> None:
        graph = Volatile().open_legacy_graph(LAYOUT_COMPACT)
        newer = fresh()
        earlier = fresh()
        ref = _m_put.put_supersedes(graph, newer, earlier)
        self.assertIsInstance(ref, bytes)
        out = graph.list_sides(Graph_ListSidesQuery(newer, SUPERSEDES))
        self.assertEqual([side.To for side in out], [earlier])
        rev = graph.list_sides(Graph_ListSidesQuery(earlier, SUPERSEDED_BY))
        self.assertEqual([side.To for side in rev], [newer])

    def test_puts_both_sides_files(self) -> None:
        graph = _graph_files(self)
        newer = fresh()
        earlier = fresh()
        ref = _m_put.put_supersedes(graph, newer, earlier)
        self.assertIsInstance(ref, bytes)
        out = graph.list_sides(Graph_ListSidesQuery(newer, SUPERSEDES))
        self.assertEqual([side.To for side in out], [earlier])

    def test_second_write_conflicts_when_already_superseded(self) -> None:
        for layout in (LAYOUT_COMPACT, _m_graph.LAYOUT_PER_EDGE):
            with self.subTest(layout=layout):
                graph = Volatile().open_legacy_graph(layout)
                first, earlier, second = fresh(), fresh(), fresh()
                self.assertIsInstance(_m_put.put_supersedes(graph, first, earlier), bytes)
                again = _m_put.put_supersedes(graph, second, earlier)
                self.assertIsInstance(again, Conflict)
                self.assertEqual(graph.list_sides(Graph_ListSidesQuery(second, SUPERSEDES)), ())
                reverse = graph.list_sides(Graph_ListSidesQuery(earlier, SUPERSEDED_BY))
                self.assertEqual([side.To for side in reverse], [first])


if __name__ == '__main__':
    unittest.main()
