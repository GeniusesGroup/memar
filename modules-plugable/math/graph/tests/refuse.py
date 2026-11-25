#!/usr/bin/env python3
# For license and copyright information please see the LEGAL file in the code repository
from __future__ import annotations
from modules.identity.identifier.spelling import parse, text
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
_m_store = import_module('modules.computer.memory.store.protocol.store')
_m_volatile = import_module('modules.computer.memory.volatile.volatile')
_m_graph = import_module('modules-plugable.math.graph.graph')
_m_errors = import_module('modules-plugable.math.graph.errors.errors')
_m_side = import_module('modules-plugable.math.graph.side_structural')
Refusal = _m_store.Refusal
Refused = _m_store.Refused
Graph_Store = _m_graph.Graph_Store
Graph_PutEdge = _m_graph.Graph_PutEdge
LAYOUT_COMPACT = _m_graph.LAYOUT_COMPACT
Bad = _m_errors.Bad
REL = parse('20000101-T000000.000000000Z-00000000000000a1')
REV = parse('20000101-T000000.000000000Z-00000000000000a2')
FIELD = text(parse('20000101-T000000.000000000Z-00000000000000f1'))
FROM = parse('20000101-T000000.000000000Z-00000000000000aa')
TO = parse('20000101-T000000.000000000Z-00000000000000bb')

class RefuseNonGraph(unittest.TestCase):

    def test_ascii_relation_is_refused(self) -> None:
        g = Graph_Store(_m_volatile.Volatile(), LAYOUT_COMPACT)
        answer = g.put_edge(Graph_PutEdge(LAYOUT_COMPACT, FROM, b'knows', TO, b'known-by', b''))
        self.assertIsInstance(answer, Refused)
        self.assertEqual(answer.reason, Refusal.MALFORMED)
        self.assertEqual(answer.detail, Bad.RELATION.summary())

    def test_identifier_relation_with_english_field_keys_is_refused(self) -> None:
        g = Graph_Store(_m_volatile.Volatile(), LAYOUT_COMPACT)
        fields = json.dumps({'priority': 9}).encode('utf-8')
        answer = g.put_edge(Graph_PutEdge(LAYOUT_COMPACT, FROM, REL, TO, REV, fields))
        self.assertIsInstance(answer, Refused)
        self.assertEqual(answer.detail, Bad.FIELDS.summary())

    def test_identifier_relation_and_identifier_fields_commit(self) -> None:
        g = Graph_Store(_m_volatile.Volatile(), LAYOUT_COMPACT)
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
