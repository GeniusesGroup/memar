#!/usr/bin/env python3
# For license and copyright information please see the LEGAL file in the code repository
from __future__ import annotations
TIER = 'unit'
BUDGET_SECONDS = 10
import sys
import unittest
from importlib import import_module
from pathlib import Path
TESTS = Path(__file__).resolve().parent
TOP = next((p for p in TESTS.parents if (p / 'modules-plugable').is_dir() and (p / 'bundles').is_dir()))
sys.path.insert(0, str(TOP))
sys.dont_write_bytecode = True
from modules.identity.identifier.spelling import fresh, text
_m_volatile = import_module('modules.computer.memory.volatile.volatile')
_m_graph = import_module('modules-plugable.math.graph.graph')
_m_prep = import_module('modules.knowledge.content.services.prepare.prepare')
_m_gp = import_module('modules.knowledge.content.edges.preparation.graph_preparation')
Volatile = _m_volatile.Volatile
Graph_Store = _m_graph.Graph_Store
LAYOUT_COMPACT = _m_graph.LAYOUT_COMPACT
PreparationArtifact = _m_prep.PreparationArtifact
KIND_NORMALIZED = _m_prep.KIND_NORMALIZED_TEXT
source_hash = _m_prep.source_hash
put_has_preparation = _m_gp.put_has_preparation
list_has_preparation = _m_gp.list_has_preparation
HAS_PREPARATION = _m_gp.HAS_PREPARATION


def opened():
    return Graph_Store(Volatile(), LAYOUT_COMPACT)


class GraphPreparation(unittest.TestCase):

    def test_put_then_list_returns_artifact_fields(self) -> None:
        g = opened()
        body = 'Café'
        art = PreparationArtifact(
            artifact_id='prep:1',
            content_id=text(fresh()),
            kind=KIND_NORMALIZED,
            prepared_from_hash=source_hash(body),
            preparer_tag='normalize-1',
            body=body,
        )
        ref = put_has_preparation(g, art)
        self.assertIsInstance(ref, bytes)
        self.assertTrue(ref)
        listed = list_has_preparation(g, art.content_id)
        self.assertEqual(len(listed), 1)
        got = listed[0]
        self.assertEqual(got.artifact_id, art.artifact_id)
        self.assertEqual(got.content_id, art.content_id)
        self.assertEqual(got.kind, art.kind)
        self.assertEqual(got.prepared_from_hash, art.prepared_from_hash)
        self.assertEqual(got.preparer_tag, art.preparer_tag)
        self.assertEqual(got.body, art.body)
        self.assertFalse(got.is_content)
        self.assertEqual(g.count_sides(_m_gp.content_node(art.content_id), HAS_PREPARATION), 1)

    def test_string_content_id_is_stable_node(self) -> None:
        g = opened()
        art = PreparationArtifact(
            artifact_id='prep:2',
            content_id='c-local-1',
            kind=KIND_NORMALIZED,
            prepared_from_hash=source_hash('x'),
            preparer_tag='t',
            body='x',
        )
        put_has_preparation(g, art)
        again = list_has_preparation(g, 'c-local-1')
        self.assertEqual(len(again), 1)
        self.assertEqual(again[0].artifact_id, 'prep:2')


if __name__ == '__main__':
    unittest.main()
