#!/usr/bin/env python3
# For license and copyright information please see the LEGAL file in the code repository
from __future__ import annotations
TIER = 'unit'
BUDGET_SECONDS = 60
import sys
import unittest
from importlib import import_module
from pathlib import Path
TESTS = Path(__file__).resolve().parent
TOP = next(p for p in TESTS.parents if p.name == 'memar')
if str(TOP) not in sys.path:
    sys.path.insert(0, str(TOP))
store = import_module('modules.computer.memory.store.protocol.store')
volatile = import_module('modules.computer.memory.volatile.volatile')
catalog_module = import_module('modules.computer.memory.store.catalog')
Store_Catalog = catalog_module.Store_Catalog
CatalogLimitInvalid = catalog_module.CatalogLimitInvalid
CatalogStale = catalog_module.CatalogStale

class Adapter_Without_Store_Identity:

    def __init__(self, inner) -> None:
        self._inner = inner
        self.parameters = inner.parameters
        self.limits = inner.limits
        self.capabilities = inner.capabilities

    def get(self, addresses):
        return self._inner.get(addresses)

    def list(self, *args, **kwargs):
        return self._inner.list(*args, **kwargs)

    def batch(self, *args, **kwargs):
        return self._inner.batch(*args, **kwargs)

    def state(self):
        return self._inner.state()

    def changes(self, since):
        return self._inner.changes(since)

    def stats(self):
        return self._inner.stats()

class StoreIdentity(unittest.TestCase):

    def test_identifier_is_assigned_once_and_recovered_by_an_open_of_the_same_store(self) -> None:
        raw = volatile.Volatile()
        first = Store_Catalog(Adapter_Without_Store_Identity(raw))
        reopened = Store_Catalog(Adapter_Without_Store_Identity(raw.open()))
        self.assertEqual(first.get_store_identifier(), reopened.get_store_identifier())
        self.assertEqual(len(first.get_store_identifier()), 16)

    def test_new_volatile_store_gets_its_own_identifier(self) -> None:
        first = Store_Catalog(volatile.Volatile())
        second = Store_Catalog(volatile.Volatile())
        self.assertNotEqual(first.get_store_identifier(), second.get_store_identifier())

    def test_volatile_store_exposes_identity_stable_across_its_open_views(self) -> None:
        raw = volatile.Volatile()
        self.assertEqual(raw.get_store_identifier(), raw.open().get_store_identifier())
        self.assertNotEqual(raw.get_store_identifier(), volatile.Volatile().get_store_identifier())

    def test_reserved_metadata_addresses_are_not_caller_accessible(self) -> None:
        catalog = Store_Catalog(volatile.Volatile())
        address = b'\x00memar/application-value'
        self.assertIsInstance(catalog.get((address,)), store.Refused)
        self.assertIsInstance(catalog.batch((), ((address, b'value'),)), store.Refused)

    def test_reserved_metadata_is_hidden_from_caller_list_and_changes(self) -> None:
        catalog = Store_Catalog(volatile.Volatile())
        state = catalog.state()
        graph_id = bytes([0x2a]) * 16
        catalog.register_graph(graph_id)
        self.assertEqual(catalog.list(), ())
        self.assertEqual(catalog.changes(state), ())

class GraphCatalog(unittest.TestCase):

    def setUp(self) -> None:
        self.catalog = Store_Catalog(volatile.Volatile())
        self.store_id = self.catalog.get_store_identifier()
        self.graph_ids = tuple(bytes([0x20 + i]) * 16 for i in range(5))

    def test_graph_identifiers_are_sorted_and_page_without_overlap(self) -> None:
        for identifier in reversed(self.graph_ids):
            self.catalog.register_graph(identifier)
        first = self.catalog.list_graphs_by_store(self.store_id, 2)
        second = self.catalog.list_graphs_by_store(self.store_id, 2, first.next_cursor)
        third = self.catalog.list_graphs_by_store(self.store_id, 2, second.next_cursor)
        self.assertEqual(first.graph_identifiers, self.graph_ids[:2])
        self.assertEqual(second.graph_identifiers, self.graph_ids[2:4])
        self.assertEqual(third.graph_identifiers, self.graph_ids[4:])
        self.assertIsNone(third.next_cursor)
        self.assertEqual(first.revision, second.revision)

    def test_catalog_change_rejects_a_continuation(self) -> None:
        for identifier in self.graph_ids[:3]:
            self.catalog.register_graph(identifier)
        first = self.catalog.list_graphs_by_store(self.store_id, 1)
        self.catalog.register_graph(self.graph_ids[3])
        with self.assertRaises(CatalogStale):
            self.catalog.list_graphs_by_store(self.store_id, 1, first.next_cursor)

    def test_catalog_change_during_page_assembly_discards_the_page(self) -> None:
        self.catalog.register_graph(self.graph_ids[0])
        raw = self.catalog._store
        original_list = raw.list

        def mutate_after_list(*args, **kwargs):
            result = original_list(*args, **kwargs)
            self.catalog.register_graph(self.graph_ids[1])
            return result

        raw.list = mutate_after_list
        with self.assertRaises(CatalogStale):
            self.catalog.list_graphs_by_store(self.store_id, 1)

    def test_cursor_cannot_be_reused_for_a_different_store(self) -> None:
        for identifier in self.graph_ids[:2]:
            self.catalog.register_graph(identifier)
        first = self.catalog.list_graphs_by_store(self.store_id, 1)
        other = Store_Catalog(volatile.Volatile())
        with self.assertRaises(CatalogStale):
            other.list_graphs_by_store(other.get_store_identifier(), 1, first.next_cursor)

    def test_page_limit_is_bounded(self) -> None:
        for limit in (0, 257):
            with self.subTest(limit=limit), self.assertRaises(CatalogLimitInvalid):
                self.catalog.list_graphs_by_store(self.store_id, limit)

    def test_graph_identifier_with_ff_prefix_is_not_excluded_by_the_range_bound(self) -> None:
        identifier = b'\xff' + bytes(15)
        self.catalog.register_graph(identifier)
        page = self.catalog.list_graphs_by_store(self.store_id, 1)
        self.assertEqual(page.graph_identifiers, (identifier,))

    def test_registration_refuses_a_store_without_atomic_batches(self) -> None:
        non_atomic = Store_Catalog(volatile.Volatile(atomic_batch=False))
        with self.assertRaises(catalog_module.CatalogUnavailable):
            non_atomic.register_graph(self.graph_ids[0])

if __name__ == '__main__':
    unittest.main()
