#!/usr/bin/env python3
# For license and copyright information please see the LEGAL file in the code repository
from __future__ import annotations
import sys
import unittest
from importlib import import_module
from pathlib import Path

TIER = 'unit'
BUDGET_SECONDS = 60
TOP = next(p for p in Path(__file__).resolve().parents if p.name == 'memar')
if str(TOP) not in sys.path:
    sys.path.insert(0, str(TOP))
_volatile = import_module('modules.computer.memory.volatile.volatile')
_catalog = import_module('modules.math.graph.catalog')
_listing = import_module('modules.math.graph.services.list-graphs.list_graphs')


class GraphCatalog(unittest.TestCase):

    def setUp(self) -> None:
        raw = _volatile.Volatile()
        self.catalog = _catalog.Graph_Catalog.from_engine(raw._memory)
        self.graph_ids = tuple(bytes([n]) * 16 for n in (0x31, 0x32, 0x33))
        for identifier in self.graph_ids:
            self.catalog.register_graph(identifier)
        self.service = _listing.List_Graphs(self.catalog, b'authorized-scope')

    def test_listing_accepts_a_changed_limit_on_continuation(self) -> None:
        first, error = self.service.Invoke(_listing.List_Graphs_Request(1))
        self.assertIsNone(error)
        self.assertEqual(first.graph_identifiers, self.graph_ids[:1])
        second, error = self.service.Invoke(_listing.List_Graphs_Request(2, first.next_cursor))
        self.assertIsNone(error)
        self.assertEqual(second.graph_identifiers, self.graph_ids[1:])
        self.assertIsNone(second.next_cursor)

    def test_listing_rejects_an_invalid_limit(self) -> None:
        page, error = self.service.Invoke(_listing.List_Graphs_Request(0))
        self.assertIsNone(page)
        self.assertEqual(error.reason.code, 'QueryLimitInvalid')

    def test_cursor_is_bound_to_scope_and_revision(self) -> None:
        first, error = self.service.Invoke(_listing.List_Graphs_Request(1))
        self.assertIsNone(error)
        other = _listing.List_Graphs(self.catalog, b'other-scope')
        page, error = other.Invoke(_listing.List_Graphs_Request(1, first.next_cursor))
        self.assertIsNone(page)
        self.assertEqual(error.reason.code, 'QueryStale')
        self.catalog.register_graph(b'z' * 16)
        page, error = self.service.Invoke(_listing.List_Graphs_Request(1, first.next_cursor))
        self.assertIsNone(page)
        self.assertEqual(error.reason.code, 'QueryStale')


if __name__ == '__main__':
    unittest.main()
