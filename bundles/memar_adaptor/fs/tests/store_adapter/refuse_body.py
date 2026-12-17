#!/usr/bin/env python3
# For license and copyright information please see the LEGAL file in the code repository
from __future__ import annotations
from secrets import token_hex
from modules.identity.identifier.spelling import parse, text
TIER = 'integration'
BUDGET_SECONDS = 60
import json
import sys
import unittest
from importlib import import_module
from pathlib import Path
TESTS = Path(__file__).resolve().parent
TOP = next((p for p in TESTS.parents if (p / 'modules-plugable').is_dir() and (p / 'bundles').is_dir()))
for _each in (TOP / 'bundles' / 'memar' / 'services', TOP):
    if str(_each) not in sys.path:
        sys.path.insert(0, str(_each))
sys.dont_write_bytecode = True
_m_files = import_module('bundles.memar_adaptor.fs.services.store_adapter.filesystem')
_m_graph = import_module('modules-plugable.math.graph.graph')
_m_side = import_module('modules-plugable.math.graph.side_structural')
_m_scratch = import_module('modules.process.test.services.test_scratch')
_m_errors = import_module('bundles.memar_adaptor.fs.services.store_adapter.errors.errors')
Graph_Store = _m_graph.Graph_Store
Graph_PutEdge = _m_graph.Graph_PutEdge
LAYOUT_COMPACT = _m_graph.LAYOUT_COMPACT
BadBody = _m_errors.BadBody
REL = parse('19730727-T025950.684291072Z-80000000000000A1')
REV = parse('19730727-T025950.684291072Z-80000000000000A2')
FIELD = text(parse('19730727-T025950.684291072Z-80000000000000F1'))
LEFT = parse('19730727-T025950.684291072Z-80000000000000AA')
RIGHT = parse('19730727-T025950.684291072Z-80000000000000BB')
MADE: list = []

def make_local():
    folder = _m_scratch.suite_scratch() / f'files-refuse-{token_hex(6)}'
    project = folder / 'project'
    project.mkdir(parents=True)
    root = folder / 'memory'
    adapter = _m_files.Filesystem_Memory_Binding(str(project), memory_root=str(root))
    MADE.append((adapter, folder))
    return adapter, root

def clean_up() -> None:
    while MADE:
        adapter, folder = MADE.pop()
        if adapter is not None:
            adapter.close()
        if folder.exists():
            _m_scratch.remove_tree(folder)

class RefuseBody(unittest.TestCase):

    def tearDown(self) -> None:
        clean_up()

    def test_disk_side_uses_structural_type_identifiers(self) -> None:
        adapter, root = make_local()
        store = adapter._medium_of()
        graph = Graph_Store.from_engine(store, LAYOUT_COMPACT)
        fields = json.dumps({FIELD: 1}, separators=(',', ':')).encode('utf-8')
        ref = graph.put_edge(Graph_PutEdge(LAYOUT_COMPACT, LEFT, REL, RIGHT, REV, fields))
        self.assertIsInstance(ref, bytes)
        left_body = json.loads((root / text(LEFT)).read_text(encoding='utf-8'))
        rel_key = text(REL)
        self.assertIn(rel_key, left_body)
        side = left_body[rel_key][0]
        self.assertEqual(set(side.keys()), set(_m_side.SIDE_KEYS))
        self.assertEqual(side[_m_side.TO_KEY], text(RIGHT))
        self.assertEqual(side[_m_side.FIELDS_KEY], {FIELD: 1})
        self.assertNotIn('slot', side)
        self.assertNotIn('fields', side)

    def test_invalid_legacy_relation_key_is_refused(self) -> None:
        adapter, root = make_local()
        store = adapter._medium_of()
        graph_files = _m_files._m_graph_files
        key = graph_files.graph_address(graph_files.TAG_COMPACT, LEFT, b'bad')
        with self.assertRaises(BadBody):
            store.commit(store.snapshot(), [(key, b'invalid')])
        self.assertFalse(store._journal_file().exists())

if __name__ == '__main__':
    unittest.main()
