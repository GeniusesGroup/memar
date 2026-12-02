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
_volatile = import_module('modules.computer.memory.volatile.volatile')
_catalog = import_module('modules.computer.memory.store.catalog')
_service = import_module('modules.computer.memory.store.services.list-graphs-by-store.list_graphs_by_store')

class ListGraphsByStore(unittest.TestCase):

    def setUp(self) -> None:
        self.store = _catalog.Store_Catalog(_volatile.Volatile())
        self.store_identifier = self.store.get_store_identifier()
        self.graph_ids = (bytes([0x31]) * 16, bytes([0x32]) * 16, bytes([0x33]) * 16)
        for identifier in self.graph_ids:
            self.store.register_graph(identifier)
        self.service = _service.List_Graphs_By_Store(self.store)

    def test_do_returns_a_bounded_page_with_revision_and_next_cursor(self) -> None:
        request = _service.List_Graphs_By_Store_Request(self.store_identifier, 2)
        response, error = self.service.Do(request)
        self.assertIsNone(error)
        self.assertEqual(response.graph_identifiers, self.graph_ids[:2])
        self.assertIsInstance(response.revision, bytes)
        self.assertIsInstance(response.next_cursor, bytes)

    def test_do_keeps_invalid_limit_on_the_error_channel(self) -> None:
        request = _service.List_Graphs_By_Store_Request(self.store_identifier, 0)
        response, error = self.service.Do(request)
        self.assertIsNone(response)
        self.assertIsInstance(error, _service.List_Graphs_By_Store_Handler_Error)

if __name__ == '__main__':
    unittest.main()
