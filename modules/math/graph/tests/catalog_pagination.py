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
volatile = import_module('modules.computer.memory.volatile.volatile')
catalog = import_module('modules.math.graph.catalog')
listing = import_module('modules.math.graph.services.list-graphs.list_graphs')


class GraphCatalogPagination(unittest.TestCase):
    def test_identity_is_persisted_across_reopened_bindings(self) -> None:
        raw = volatile.Volatile()
        first = catalog.Graph_Catalog.from_engine(raw._memory)
        reopened = catalog.Graph_Catalog.from_engine(raw.open()._memory)
        self.assertEqual(first.source_identifier(), reopened.source_identifier())
        self.assertEqual(len(first.source_identifier()), 16)

    def test_changes_during_page_assembly_discard_the_page(self) -> None:
        raw = volatile.Volatile()
        held = catalog.Graph_Catalog.from_engine(raw._memory)
        held.register_graph(b'a' * 16)
        original = held._store.list

        def change(*args, **kwargs):
            result = original(*args, **kwargs)
            held.register_graph(b'b' * 16)
            return result

        held._store.list = change
        page, error = listing.List_Graphs(held, b'scope').Invoke(listing.List_Graphs_Request(1))
        self.assertIsNone(page)
        self.assertEqual(error.reason.code, 'QueryStale')

    def test_cursor_cannot_be_reused_for_another_source(self) -> None:
        first = catalog.Graph_Catalog.from_engine(volatile.Volatile()._memory)
        first.register_graph(b'a' * 16)
        first.register_graph(b'b' * 16)
        page, error = listing.List_Graphs(first, b'scope').Invoke(listing.List_Graphs_Request(1))
        self.assertIsNone(error)
        other = catalog.Graph_Catalog.from_engine(volatile.Volatile()._memory)
        response, error = listing.List_Graphs(other, b'scope').Invoke(listing.List_Graphs_Request(1, page.next_cursor))
        self.assertIsNone(response)
        self.assertEqual(error.reason.code, 'QueryStale')

    def test_high_identifier_is_included(self) -> None:
        held = catalog.Graph_Catalog.from_engine(volatile.Volatile()._memory)
        identifier = b'\xff' + bytes(15)
        held.register_graph(identifier)
        self.assertEqual(held.identifiers_after(None, 1), (identifier,))

    def test_registration_requires_atomic_batches(self) -> None:
        class NonAtomic:
            capabilities = frozenset()
        with self.assertRaises(ValueError):
            catalog.Graph_Catalog.from_engine(NonAtomic())


if __name__ == '__main__':
    unittest.main()
