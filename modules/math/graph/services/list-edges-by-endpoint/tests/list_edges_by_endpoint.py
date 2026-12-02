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
_store_catalog = import_module('modules.computer.memory.store.catalog')
_graph = import_module('modules.math.graph.graph')
_core_tests = import_module('modules.math.graph.tests.core_graph')
_service = import_module('modules.math.graph.services.list-edges-by-endpoint.list_edges_by_endpoint')

class ListEdgesByEndpoint(unittest.TestCase):

    def setUp(self) -> None:
        self.raw = _volatile.Volatile()
        self.types = (_core_tests.Type_Value(b't' * 16), _core_tests.Type_Value(b'u' * 16))
        self.runtime = _core_tests.Runtime_Bindings(*self.types)
        self.graph = _graph.Graph_Store(_store_catalog.Store_Catalog(self.raw), b'g' * 16, self.runtime)
        self.source = _graph.Graph_Node(self.types[0], b'n' * 16)
        self.target = _graph.Graph_Node(self.types[0], b'm' * 16)
        self.third = _graph.Graph_Node(self.types[0], b'o' * 16)
        for node in (self.source, self.target, self.third):
            self.assertIsNone(self.graph.AddNode(node))
        self.edges = (
            _graph.Graph_Edge(self.types[1], b'a' * 16, ()),
            _graph.Graph_Edge(self.types[0], b'b' * 16, ()),
            _graph.Graph_Edge(self.types[1], b'c' * 16, ()),
        )
        for edge, target in zip(self.edges, (self.target, self.third, self.third)):
            self.assertIsNone(self.graph.AddEdge(_graph.Graph_Slice(self.source, edge, target)))
        self.service = _service.List_Edges_By_Endpoint(self.graph)

    def test_pages_are_bounded_and_follow_deterministic_edge_identifier_order(self) -> None:
        request = _service.List_Edges_By_Endpoint_Request(b'g' * 16, b'n' * 16, None, False, 2)
        first, error = self.service.Do(request)
        self.assertIsNone(error)
        self.assertEqual(tuple(record.edge.GetGraphEdgeIdentifier() for record in first.records), (b'b' * 16, b'a' * 16))
        self.assertIsNotNone(first.next_cursor)
        second, error = self.service.Do(_service.List_Edges_By_Endpoint_Request(
            b'g' * 16, b'n' * 16, None, False, 2, first.next_cursor))
        self.assertIsNone(error)
        self.assertEqual(tuple(record.edge.GetGraphEdgeIdentifier() for record in second.records), (b'c' * 16,))
        self.assertIsNone(second.next_cursor)
        self.assertEqual(first.revision, second.revision)

    def test_edge_type_and_direction_restrict_the_index_query(self) -> None:
        outgoing, error = self.service.Do(_service.List_Edges_By_Endpoint_Request(
            b'g' * 16, b'n' * 16, self.types[1].identifier, False, 10))
        self.assertIsNone(error)
        self.assertEqual(tuple(record.edge.GetGraphEdgeIdentifier() for record in outgoing.records), (b'a' * 16, b'c' * 16))
        incoming, error = self.service.Do(_service.List_Edges_By_Endpoint_Request(
            b'g' * 16, b'o' * 16, None, True, 10))
        self.assertIsNone(error)
        self.assertEqual(tuple(record.edge.GetGraphEdgeIdentifier() for record in incoming.records), (b'b' * 16, b'c' * 16))

    def test_stale_continuation_is_refused_after_a_graph_mutation(self) -> None:
        first, error = self.service.Do(_service.List_Edges_By_Endpoint_Request(
            b'g' * 16, b'n' * 16, None, False, 1))
        self.assertIsNone(error)
        extra = _graph.Graph_Edge(self.types[1], b'z' * 16, ())
        self.assertIsNone(self.graph.AddEdge(_graph.Graph_Slice(self.source, extra, self.target)))
        response, error = self.service.Do(_service.List_Edges_By_Endpoint_Request(
            b'g' * 16, b'n' * 16, None, False, 1, first.next_cursor))
        self.assertIsNone(response)
        self.assertIsInstance(error, _service.List_Edges_By_Endpoint_Handler_Error)

    def test_stale_continuation_wins_over_missing_endpoint_after_node_removal(self) -> None:
        first, error = self.service.Do(_service.List_Edges_By_Endpoint_Request(
            b'g' * 16, b'n' * 16, None, False, 1))
        self.assertIsNone(error)
        for identifier in (b'a' * 16, b'b' * 16, b'c' * 16):
            self.assertIsNone(self.graph.RemoveEdge(identifier))
        self.assertIsNone(self.graph.RemoveNode(b'n' * 16))
        response, error = self.service.Do(_service.List_Edges_By_Endpoint_Request(
            b'g' * 16, b'n' * 16, None, False, 1, first.next_cursor))
        self.assertIsNone(response)
        self.assertEqual(error.reason.code, 'QueryStale')

    def test_page_is_discarded_if_the_graph_changes_during_assembly(self) -> None:
        original_list = self.graph._store.list
        changed = False

        def mutate_after_list(*args, **kwargs):
            nonlocal changed
            result = original_list(*args, **kwargs)
            if not changed:
                changed = True
                extra = _graph.Graph_Edge(self.types[1], b'y' * 16, ())
                self.assertIsNone(self.graph.AddEdge(_graph.Graph_Slice(self.source, extra, self.target)))
            return result

        self.graph._store.list = mutate_after_list
        response, error = self.service.Do(_service.List_Edges_By_Endpoint_Request(
            b'g' * 16, b'n' * 16, None, False, 2))
        self.assertIsNone(response)
        self.assertIsInstance(error, _service.List_Edges_By_Endpoint_Handler_Error)

    def test_invalid_limit_uses_the_error_channel(self) -> None:
        response, error = self.service.Do(_service.List_Edges_By_Endpoint_Request(
            b'g' * 16, b'n' * 16, None, False, 0))
        self.assertIsNone(response)
        self.assertIsInstance(error, _service.List_Edges_By_Endpoint_Handler_Error)

    def test_missing_endpoint_uses_the_error_channel(self) -> None:
        response, error = self.service.Do(_service.List_Edges_By_Endpoint_Request(
            b'g' * 16, b'?' * 16, None, False, 10))
        self.assertIsNone(response)
        self.assertIsInstance(error, _service.List_Edges_By_Endpoint_Handler_Error)

if __name__ == '__main__':
    unittest.main()
