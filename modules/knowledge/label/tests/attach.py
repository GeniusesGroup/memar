#!/usr/bin/env python3
# For license and copyright information please see the LEGAL file in the code repository
from __future__ import annotations
from modules.identity.identifier.spelling import fresh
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
BUDGET_SECONDS = 30
_m_files = import_module('bundles.memar_adaptor.fs.services.store_adapter.filesystem')
_m_graph = import_module('modules-plugable.math.graph.graph')
_m_ops = import_module('modules-plugable.knowledge.label.services.graph_label_ops')
_m_relation = import_module('modules.knowledge.label.edges.label.relation')
DeclaredLabel = import_module('modules.knowledge.label.primitive.declared_label').DeclaredLabel
LAYOUT_COMPACT = _m_graph.LAYOUT_COMPACT

class Label_Sample(DeclaredLabel):
    title = 'Sample'
    id = '20261017-T131924.456002609Z-8D0E5B7C1E2F9A40'

class Attach(unittest.TestCase):

    def setUp(self) -> None:
        self.scratch = tempfile.TemporaryDirectory(dir=suite_scratch())
        self.addCleanup(self.scratch.cleanup)
        root = Path(self.scratch.name)
        project = root / 'project'
        project.mkdir()
        memory = root / 'memory'
        memory.mkdir()
        adapter = _m_files.Filesystem_Memory_Binding(str(project), memory_root=str(memory))
        self.graph = adapter.open_legacy_graph(None, LAYOUT_COMPACT)
        self.addCleanup(self.graph.close)

    def test_put_label_uses_label_relation_to_status_identifier(self) -> None:
        thing = fresh()
        sample = Label_Sample.label
        _m_ops.put_label(self.graph, thing, sample)
        held = _m_ops.list_label_ids(self.graph, thing)
        self.assertEqual(held, [_m_relation.id_bytes(sample)])
        self.assertEqual(self.graph.count_sides(thing, b'sample'), 0)

if __name__ == '__main__':
    unittest.main()
