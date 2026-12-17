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
_m_errors = import_module('modules-plugable.math.graph.errors.errors')
_m_side = import_module('modules-plugable.math.graph.side_structural')
Refusal = _m_store.Refusal
Refused = _m_store.Refused
Graph_Store = _m_graph.Graph_Store
Graph_PutEdge = _m_graph.Graph_PutEdge
Graph_GetSideQuery = _m_graph.Graph_GetSideQuery
LAYOUT_COMPACT = _m_graph.LAYOUT_COMPACT
Bad = _m_errors.Bad
REL = specimen(0xa1)
REV = specimen(0xa2)
FIELD = text(specimen(0xf1))
FROM = specimen(0xaa)
TO = specimen(0xbb)

class RefuseNonGraph(unittest.TestCase):

    def test_ascii_relation_is_refused(self) -> None:
        g = _m_volatile.Volatile().open_legacy_graph(LAYOUT_COMPACT)
        answer = g.put_edge(Graph_PutEdge(LAYOUT_COMPACT, FROM, b'knows', TO, b'known-by', b''))
        self.assertIsInstance(answer, Refused)
        self.assertEqual(answer.reason, Refusal.MALFORMED)
        self.assertEqual(answer.detail, Bad.RELATION.summary())

    def test_typed_fields_payload_is_stored_opaquely(self) -> None:
        g = _m_volatile.Volatile().open_legacy_graph(LAYOUT_COMPACT)
        fields = json.dumps([{
            'type_identifier': text(specimen(0xb1)),
            'format': 'utf-8',
            'encoded': 'cHJpb3JpdHk=',
        }], separators=(',', ':')).encode('utf-8')
        answer = g.put_edge(Graph_PutEdge(LAYOUT_COMPACT, FROM, REL, TO, REV, fields))
        self.assertIsInstance(answer, bytes)
        stored = g.get_side(Graph_GetSideQuery(FROM, REL, TO))
        self.assertTrue(stored.Found)
        self.assertEqual(stored.Fields, fields)

    def test_non_bytes_fields_are_refused(self) -> None:
        g = _m_volatile.Volatile().open_legacy_graph(LAYOUT_COMPACT)
        answer = g.put_edge(Graph_PutEdge(LAYOUT_COMPACT, FROM, REL, TO, REV, 'not bytes'))
        self.assertIsInstance(answer, Refused)
        self.assertEqual(answer.detail, Bad.FIELDS.summary())

    def test_identifier_relation_and_identifier_fields_commit(self) -> None:
        g = _m_volatile.Volatile().open_legacy_graph(LAYOUT_COMPACT)
        fields = json.dumps({FIELD: 9}, separators=(',', ':')).encode('utf-8')
        answer = g.put_edge(Graph_PutEdge(LAYOUT_COMPACT, FROM, REL, TO, REV, fields))
        self.assertIsInstance(answer, bytes)

    def test_structural_identifiers_have_reversible_spellings(self) -> None:
        self.assertEqual(_m_side.relation_from_part_key(_m_side.SLOT_KEY.encode('ascii')), _m_side.SLOT_BYTES)
        self.assertEqual(_m_side.relation_from_part_key(_m_side.TO_KEY.encode('ascii')), _m_side.TO_BYTES)
        self.assertEqual(_m_side.relation_from_part_key(_m_side.FIELDS_KEY.encode('ascii')), _m_side.FIELDS_BYTES)
        self.assertEqual(_m_side.relation_from_part_key(_m_side.ENDED_KEY.encode('ascii')), _m_side.ENDED_BYTES)

if __name__ == '__main__':
    unittest.main()
