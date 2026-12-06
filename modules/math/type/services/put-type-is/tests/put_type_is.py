#!/usr/bin/env python3
# For license and copyright information please see the LEGAL file in the code repository
from __future__ import annotations
TIER = 'unit'
BUDGET_SECONDS = 30
import sys
import tempfile
import unittest
import uuid
from importlib import import_module
from pathlib import Path
TESTS = Path(__file__).resolve().parent
TOP = next(p for p in TESTS.parents if (p / 'modules-plugable').is_dir() and (p / 'bundles').is_dir())
sys.path.insert(0, str(TOP / 'bundles' / 'memar' / 'services'))
sys.path.insert(1, str(TOP / 'bundles' / 'memar'))
sys.path.insert(2, str(TOP))
sys.dont_write_bytecode = True
suite_scratch = import_module('modules.process.test.services.test_scratch').suite_scratch
_m_files = import_module('modules-plugable.computer.memory.store.files.files')
_m_volatile = import_module('modules.computer.memory.volatile.volatile')
_m_graph = import_module('modules-plugable.computer.memory.store.graph.graph')
_m_put = import_module('modules.computer.type.services.put-type-is.put_type_is')
_m_type_is = import_module('modules.computer.type.labels.type_is')
_m_classifies = import_module('modules.computer.type.labels.classifies')
Volatile = _m_volatile.Volatile
Graph_Store = _m_graph.Graph_Store
LAYOUT_COMPACT = _m_graph.LAYOUT_COMPACT
Graph_ListSidesQuery = _m_graph.Graph_ListSidesQuery
TYPE_IS = uuid.UUID(_m_type_is.Label_Type_Is.id).bytes
CLASSIFIES = uuid.UUID(_m_classifies.Label_Classifies.id).bytes


def _assert_type_is(graph, node: bytes, type_id: bytes) -> None:
    ref = _m_put.put_type_is(graph, node, type_id)
    assert isinstance(ref, bytes)
    out = graph.list_sides(Graph_ListSidesQuery(node, TYPE_IS))
    assert [side.To for side in out] == [type_id]
    rev = graph.list_sides(Graph_ListSidesQuery(type_id, CLASSIFIES))
    assert [side.To for side in rev] == [node]


class PutTypeIs(unittest.TestCase):

    def test_puts_type_is_and_classifies_volatile(self) -> None:
        _assert_type_is(Graph_Store(Volatile(), LAYOUT_COMPACT), uuid.uuid7().bytes, uuid.uuid7().bytes)

    def test_puts_type_is_and_classifies_files(self) -> None:
        scratch = tempfile.TemporaryDirectory(dir=suite_scratch())
        self.addCleanup(scratch.cleanup)
        root = Path(scratch.name)
        project = root / 'project'
        memory = root / 'memory'
        project.mkdir()
        memory.mkdir()
        adapter = _m_files.FilesAdapter(str(project), memory_root=str(memory))
        self.addCleanup(adapter.close)
        _assert_type_is(Graph_Store(adapter.open(), LAYOUT_COMPACT), uuid.uuid7().bytes, uuid.uuid7().bytes)


if __name__ == '__main__':
    unittest.main()
