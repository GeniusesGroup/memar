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
_m_prov = import_module('modules.knowledge.content.services.provenance.provenance')
_m_gp = import_module('modules.knowledge.content.services.provenance.graph_provenance')
Volatile = _m_volatile.Volatile
Graph_Store = _m_graph.Graph_Store
LAYOUT_COMPACT = _m_graph.LAYOUT_COMPACT
for_model_produced = _m_prov.for_model_produced
AdaptorAsUser = _m_prov.AdaptorAsUser
put_produced_by = _m_gp.put_produced_by
get_produced_by = _m_gp.get_produced_by
PRODUCED_BY = _m_gp.PRODUCED_BY


def opened():
    return Graph_Store(Volatile(), LAYOUT_COMPACT)


class GraphProvenance(unittest.TestCase):

    def test_put_then_get_keep_fields(self) -> None:
        g = opened()
        content_id = text(fresh())
        att = for_model_produced(
            family='acme-writer',
            model_version='2026-11-01',
            bag_content_ids=('t:1', 't:2'),
            adaptor='cli',
        )
        ref = put_produced_by(g, content_id, att)
        self.assertIsInstance(ref, bytes)
        self.assertTrue(ref)
        got = get_produced_by(g, content_id)
        self.assertIsNotNone(got)
        assert got is not None
        self.assertEqual(got.user_id, att.user_id)
        self.assertEqual(got.model_version, att.model_version)
        self.assertEqual(got.bag_content_ids, att.bag_content_ids)
        self.assertEqual(got.adaptor, att.adaptor)
        self.assertEqual(g.count_sides(_m_gp.content_node(content_id), PRODUCED_BY), 1)

    def test_adaptor_family_still_refused_before_put(self) -> None:
        with self.assertRaises(AdaptorAsUser):
            for_model_produced(family='cursor', model_version='x', bag_content_ids=(), adaptor='cli')


if __name__ == '__main__':
    unittest.main()
