#!/usr/bin/env python3
# For license and copyright information please see the LEGAL file in the code repository
from __future__ import annotations
from secrets import token_hex
from modules.identity.identifier.spelling import parse, text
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
TIER = 'integration'
BUDGET_SECONDS = 60
_m_files = import_module('bundles.memar_adaptor.fs.services.store_adapter.filesystem')
_m_graph = import_module('modules-plugable.math.graph.graph')
_m_side = import_module('modules-plugable.math.graph.side_structural')
_m_scratch = import_module('modules.process.test.services.test_scratch')
Graph_Store = _m_graph.Graph_Store
Graph_PutEdge = _m_graph.Graph_PutEdge
Graph_ListSidesQuery = _m_graph.Graph_ListSidesQuery
LAYOUT_COMPACT = _m_graph.LAYOUT_COMPACT
DIRECTION_IN = _m_graph.DIRECTION_IN
REL = parse('19730727-T025950.684291072Z-80000000000000A1')
REV = parse('19730727-T025950.684291072Z-80000000000000A2')
FIELD = text(parse('19730727-T025950.684291072Z-80000000000000F1'))
MADE: list = []

def make_local():
    folder = _m_scratch.suite_scratch() / f'files-graph-{token_hex(6)}'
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

class GraphInVertexFile(unittest.TestCase):

    def tearDown(self) -> None:
        clean_up()

    def test_compact_edges_land_as_relation_arrays_on_vertex_identifier_file(self) -> None:
        adapter, root = make_local()
        store = adapter._medium_of()
        graph = Graph_Store.from_engine(store, LAYOUT_COMPACT)
        left = parse('19730727-T025950.684291072Z-80000000000000AA')
        right = parse('19730727-T025950.684291072Z-80000000000000BB')
        fields = json.dumps({FIELD: 1}, separators=(',', ':')).encode('utf-8')
        ref = graph.put_edge(Graph_PutEdge(LAYOUT_COMPACT, left, REL, right, REV, fields))
        self.assertIsInstance(ref, bytes)
        names = sorted(path.name for path in root.iterdir() if path.is_file())
        self.assertEqual(names, [
            '19730727-T025950.684291072Z-80000000000000AA',
            '19730727-T025950.684291072Z-80000000000000BB',
        ])
        left_body = json.loads((root / names[0]).read_text(encoding='utf-8'))
        rel_key = text(REL)
        self.assertIn(rel_key, left_body)
        self.assertNotIn('domains', left_body)
        self.assertNotIn('task', left_body)
        self.assertIsInstance(left_body[rel_key], list)
        side = left_body[rel_key][0]
        self.assertEqual(set(side.keys()), set(_m_side.SIDE_KEYS))
        self.assertEqual(side[_m_side.TO_KEY], '19730727-T025950.684291072Z-80000000000000BB')
        self.assertEqual(side[_m_side.FIELDS_KEY], {FIELD: 1})
        self.assertNotIn('inbound_ref', side)
        self.assertNotIn('reverse_ref', side)
        right_body = json.loads((root / names[1]).read_text(encoding='utf-8'))
        rev_key = text(REV)
        self.assertIn(rev_key, right_body)
        for body in (left_body, right_body):
            for key in body:
                self.assertFalse(key.startswith('@') or key.startswith('<'), key)
        listed = graph.list_sides(Graph_ListSidesQuery(left, REL))
        self.assertEqual(len(listed), 1)
        self.assertEqual(listed[0].To, right)
        self.assertEqual(json.loads(listed[0].Fields.decode('utf-8')), {FIELD: 1})
        inbound = graph.expand(right, REL, DIRECTION_IN, 0)
        self.assertEqual(len(inbound), 1)
        self.assertEqual(inbound[0][1].Vertex, left)

    def test_reload_round_trips_graph_sides(self) -> None:
        adapter, root = make_local()
        store = adapter._medium_of()
        graph = Graph_Store.from_engine(store, LAYOUT_COMPACT)
        left = parse('19730727-T025950.684291072Z-80000000000000CC')
        right = parse('19730727-T025950.684291072Z-80000000000000DD')
        graph.put_edge(Graph_PutEdge(LAYOUT_COMPACT, left, REL, right, REV, b''))
        adapter.close()
        MADE.clear()
        again = _m_files.Filesystem_Memory_Binding(str(root.parent / 'project'), memory_root=str(root))
        MADE.append((again, root.parent))
        store2 = again._medium_of()
        graph2 = Graph_Store.from_engine(store2, LAYOUT_COMPACT)
        listed = graph2.list_sides(Graph_ListSidesQuery(left, REL))
        self.assertEqual(len(listed), 1)
        self.assertEqual(listed[0].To, right)

    def test_reload_preserves_exact_reverse_and_inbound_references(self) -> None:
        adapter, root = make_local()
        engine = adapter._medium_of()
        graph = Graph_Store.from_engine(engine, LAYOUT_COMPACT)
        left = parse('19730727-T025950.684291072Z-80000000000000CC')
        right = parse('19730727-T025950.684291072Z-80000000000000DD')
        graph.put_edge(Graph_PutEdge(LAYOUT_COMPACT, left, REL, right, REV, b''))
        graph.put_edge(Graph_PutEdge(LAYOUT_COMPACT, left, REL, right, None, b''))
        before = engine.snapshot()
        keys = before.keys()
        adapter.close()
        MADE.clear()
        again = _m_files.Filesystem_Memory_Binding(str(root.parent / 'project'), memory_root=str(root))
        MADE.append((again, root.parent))
        after = again._medium_of().snapshot()
        self.assertEqual(after.get(keys), before.get(keys))

if __name__ == '__main__':
    unittest.main()
