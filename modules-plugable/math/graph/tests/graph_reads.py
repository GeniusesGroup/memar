#!/usr/bin/env python3
# For license and copyright information please see the LEGAL file in the code repository
from __future__ import annotations
from modules.identity.identifier.spelling import specimen, text
TIER = 'unit'
BUDGET_SECONDS = 60
import json
import sys
import unittest
from importlib import import_module
from pathlib import Path
TESTS = Path(__file__).resolve().parent
TOP = next((p for p in TESTS.parents if (p / 'modules-plugable').is_dir() and (p / 'bundles').is_dir()))
sys.path.insert(0, str(TOP))
sys.dont_write_bytecode = True
_m_store = import_module('modules.math.graph._entries')
_m_volatile = import_module('modules.computer.memory.volatile.volatile')
_m_graph = import_module('modules-plugable.math.graph.graph')
Refusal = _m_store.Refusal
Refused = _m_store.Refused
Volatile = _m_volatile.Volatile
Graph_Store = _m_graph.Graph_Store
Graph_PutEdge = _m_graph.Graph_PutEdge
Graph_ListSidesQuery = _m_graph.Graph_ListSidesQuery
Graph_Pattern = _m_graph.Graph_Pattern
Graph_Pattern_Step = _m_graph.Graph_Pattern_Step
LAYOUTS = (_m_graph.LAYOUT_COMPACT, _m_graph.LAYOUT_PER_EDGE)
DIRECTION_OUT = _m_graph.DIRECTION_OUT
REL = specimen(1)
REV = specimen(2)
OTHER = specimen(3)
OTHER_REV = specimen(4)
ORDER = specimen(0xf1)
OTHER_FIELD = specimen(0xf2)

def fields_of(field: bytes, value) -> bytes:
    return json.dumps({text(field): value}, separators=(',', ':')).encode('utf-8')

def put(g: Graph_Store, layout: int, frm: bytes, relation: bytes, reverse: bytes, to: bytes, fields: bytes=b'') -> None:
    assert isinstance(g.put_edge(Graph_PutEdge(layout, frm, relation, to, reverse, fields)), bytes)

def listed(g: Graph_Store, relation: bytes, **kwargs):
    return g.list_sides(Graph_ListSidesQuery(b'v', relation, **kwargs))

class AbsentSide(unittest.TestCase):

    def pattern(self, absent: bool, vertex: bytes, prefix: bytes=b'', require: bool=False) -> Graph_Pattern:
        return Graph_Pattern(2, [Graph_Pattern_Step(DIRECTION_OUT, REL, 0, 1, prefix, require, absent)], 0, vertex, True, 10)

    def test_a_vertex_with_no_side_of_the_relation_is_one_row_with_the_to_slot_unbound(self) -> None:
        for layout in LAYOUTS:
            with self.subTest(layout=layout):
                g = Volatile().open_legacy_graph(layout)
                put(g, layout, b'has', REL, REV, b'x')
                rows = g.match(self.pattern(True, b'none'))
                self.assertEqual([[each.Slot for each in row] for row in rows], [[0]])
                self.assertEqual(rows[0][0].Vertex, b'none')

    def test_a_vertex_with_a_side_of_the_relation_gives_no_row(self) -> None:
        for layout in LAYOUTS:
            with self.subTest(layout=layout):
                g = Volatile().open_legacy_graph(layout)
                put(g, layout, b'has', REL, REV, b'x')
                self.assertEqual(g.match(self.pattern(True, b'has')), [])

    def test_a_side_that_fails_the_field_prefix_does_not_count_as_present(self) -> None:
        for layout in LAYOUTS:
            with self.subTest(layout=layout):
                g = Volatile().open_legacy_graph(layout)
                put(g, layout, b'has', REL, REV, b'x', fields_of(ORDER, 1))
                rows = g.match(self.pattern(True, b'has', b'{"nothing"', True))
                self.assertEqual(len(rows), 1)

    def test_an_ended_side_does_not_count_as_present(self) -> None:
        g = Volatile().open_legacy_graph(_m_graph.LAYOUT_COMPACT)
        ref = g.put_edge(Graph_PutEdge(_m_graph.LAYOUT_COMPACT, b'has', REL, b'x', REV))
        self.assertEqual(len(g.match(self.pattern(True, b'has'))), 0)
        g.end_edge(ref, b'')
        self.assertEqual(len(g.match(self.pattern(True, b'has'))), 1)

    def test_the_present_form_is_unchanged(self) -> None:
        g = Volatile().open_legacy_graph(_m_graph.LAYOUT_COMPACT)
        put(g, _m_graph.LAYOUT_COMPACT, b'has', REL, REV, b'x')
        rows = g.match(self.pattern(False, b'has'))
        self.assertEqual([each.Vertex for each in rows[0]], [b'has', b'x'])

if __name__ == '__main__':
    unittest.main()
