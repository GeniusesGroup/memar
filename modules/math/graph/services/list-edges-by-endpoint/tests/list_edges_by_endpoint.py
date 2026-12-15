#!/usr/bin/env python3
# For license and copyright information please see the LEGAL file in the code repository
from __future__ import annotations
TIER = 'unit'
BUDGET_SECONDS = 60
import json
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
_store_protocol = import_module('modules.computer.memory.store.protocol.store')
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
        first, error = self.service.Invoke(request)
        self.assertIsNone(error)
        self.assertEqual(tuple(record.edge.GetGraphEdgeIdentifier() for record in first.records), (b'b' * 16, b'a' * 16))
        self.assertIsNotNone(first.next_cursor)
        second, error = self.service.Invoke(_service.List_Edges_By_Endpoint_Request(
            b'g' * 16, b'n' * 16, None, False, 2, first.next_cursor))
        self.assertIsNone(error)
        self.assertEqual(tuple(record.edge.GetGraphEdgeIdentifier() for record in second.records), (b'c' * 16,))
        self.assertIsNone(second.next_cursor)
        self.assertEqual(first.revision, second.revision)

    def test_absent_graph_selection_uses_the_invocation_bound_graph(self) -> None:
        response, error = self.service.Invoke(_service.List_Edges_By_Endpoint_Request(
            None, b'n' * 16, None, False, 2))
        self.assertIsNone(error)
        self.assertEqual(tuple(record.edge.GetGraphEdgeIdentifier() for record in response.records),
                         (b'b' * 16, b'a' * 16))

    def test_explicit_graph_selection_must_match_the_invocation_binding(self) -> None:
        response, error = self.service.Invoke(_service.List_Edges_By_Endpoint_Request(
            b'x' * 16, b'n' * 16, None, False, 2))
        self.assertIsNone(response)
        self.assertEqual(error.reason.code, 'QueryUnavailable')

    def test_malformed_explicit_graph_selection_is_invalid_identifier(self) -> None:
        response, error = self.service.Invoke(_service.List_Edges_By_Endpoint_Request(
            b'x' * 8, b'n' * 16, None, False, 2))
        self.assertIsNone(response)
        self.assertEqual(error.reason.code, 'InvalidIdentifier')

    def test_trailing_tombstones_do_not_advertise_a_next_cursor(self) -> None:
        self.assertIsNone(self.graph.RemoveEdge(b'c' * 16))
        response, error = self.service.Invoke(_service.List_Edges_By_Endpoint_Request(
            b'g' * 16, b'n' * 16, None, False, 2))
        self.assertIsNone(error)
        self.assertEqual(tuple(record.edge.GetGraphEdgeIdentifier() for record in response.records),
                         (b'b' * 16, b'a' * 16))
        self.assertIsNone(response.next_cursor)

    def _corrupt_edge_record(self, identifier: bytes, field: str, value: str) -> None:
        address = self.graph._edge_key(identifier)
        held = self.raw.get((address,))[0]
        self.assertIsInstance(held, _store_protocol.Found)
        record = json.loads(held.value)
        record[field] = value
        answer = self.raw.batch(
            ((address, _store_protocol.token(held.value)),),
            ((address, json.dumps(record, separators=(',', ':'), sort_keys=True).encode('utf-8'),),),
        )
        self.assertIsInstance(answer, _store_protocol.Committed)

    def test_malformed_runtime_type_for_stored_edge_maps_to_query_unavailable(self) -> None:
        class MalformedType:
            def GetTypeIdentifier(self) -> bytes:
                return b'x' * 8

        self.runtime.resolve_type = lambda identifier: MalformedType()
        response, error = self.service.Invoke(_service.List_Edges_By_Endpoint_Request(
            b'g' * 16, b'n' * 16, None, False, 1))
        self.assertIsNone(response)
        self.assertEqual(error.reason.code, 'QueryUnavailable')

    def test_malformed_endpoint_precedes_invocation_binding_mismatch(self) -> None:
        response, error = self.service.Invoke(_service.List_Edges_By_Endpoint_Request(
            b'x' * 16, b'n' * 8, None, False, 1))
        self.assertIsNone(response)
        self.assertEqual(error.reason.code, 'InvalidIdentifier')

    def test_malformed_request_endpoint_and_type_remain_invalid_identifier(self) -> None:
        for endpoint, edge_type in ((b'n' * 8, None), (b'n' * 16, b't' * 8)):
            with self.subTest(endpoint_length=len(endpoint), type_length=None if edge_type is None else len(edge_type)):
                response, error = self.service.Invoke(_service.List_Edges_By_Endpoint_Request(
                    b'g' * 16, endpoint, edge_type, False, 1))
                self.assertIsNone(response)
                self.assertEqual(error.reason.code, 'InvalidIdentifier')

    def test_active_incidence_rejects_record_with_different_endpoint(self) -> None:
        self._corrupt_edge_record(b'a' * 16, 'source_identifier', (b'm' * 16).hex())
        response, error = self.service.Invoke(_service.List_Edges_By_Endpoint_Request(
            b'g' * 16, b'n' * 16, None, False, 3))
        self.assertIsNone(response)
        self.assertEqual(error.reason.code, 'QueryUnavailable')

    def test_active_incidence_rejects_record_with_different_type(self) -> None:
        self._corrupt_edge_record(b'a' * 16, 'type_identifier', self.types[0].identifier.hex())
        response, error = self.service.Invoke(_service.List_Edges_By_Endpoint_Request(
            b'g' * 16, b'n' * 16, self.types[1].identifier, False, 3))
        self.assertIsNone(response)
        self.assertEqual(error.reason.code, 'QueryUnavailable')

    def test_full_tombstone_batches_are_skipped_until_live_edges_are_found(self) -> None:
        for identifier in (b'a' * 16, b'b' * 16, b'c' * 16):
            self.assertIsNone(self.graph.RemoveEdge(identifier))
        identifiers = tuple(value.to_bytes(16, 'big') for value in range(1, 7))
        for identifier in identifiers:
            edge = _graph.Graph_Edge(self.types[0], identifier, ())
            self.assertIsNone(self.graph.AddEdge(_graph.Graph_Slice(self.source, edge, self.target)))
        for identifier in identifiers[:4]:
            self.assertIsNone(self.graph.RemoveEdge(identifier))

        first, error = self.service.Invoke(_service.List_Edges_By_Endpoint_Request(
            b'g' * 16, b'n' * 16, self.types[0].identifier, False, 1))
        self.assertIsNone(error)
        self.assertEqual(tuple(record.edge.GetGraphEdgeIdentifier() for record in first.records), (identifiers[4],))
        self.assertIsNotNone(first.next_cursor)
        second, error = self.service.Invoke(_service.List_Edges_By_Endpoint_Request(
            b'g' * 16, b'n' * 16, self.types[0].identifier, False, 1, first.next_cursor))
        self.assertIsNone(error)
        self.assertEqual(tuple(record.edge.GetGraphEdgeIdentifier() for record in second.records), (identifiers[5],))
        self.assertIsNone(second.next_cursor)

    def test_unavailable_or_malformed_index_errors_map_to_query_unavailable(self) -> None:
        for code in ('StoreUnavailable', 'StoreMalformed'):
            with self.subTest(code=code):
                def fail_index(*args, **kwargs):
                    raise _graph.Graph_Error(code, 'index failure')
                self.graph._store.list = fail_index
                response, error = self.service.Invoke(_service.List_Edges_By_Endpoint_Request(
                    b'g' * 16, b'n' * 16, None, False, 2))
                self.assertIsNone(response)
                self.assertEqual(error.reason.code, 'QueryUnavailable')

    def test_edge_type_and_direction_restrict_the_index_query(self) -> None:
        outgoing, error = self.service.Invoke(_service.List_Edges_By_Endpoint_Request(
            b'g' * 16, b'n' * 16, self.types[1].identifier, False, 10))
        self.assertIsNone(error)
        self.assertEqual(tuple(record.edge.GetGraphEdgeIdentifier() for record in outgoing.records), (b'a' * 16, b'c' * 16))
        incoming, error = self.service.Invoke(_service.List_Edges_By_Endpoint_Request(
            b'g' * 16, b'o' * 16, None, True, 10))
        self.assertIsNone(error)
        self.assertEqual(tuple(record.edge.GetGraphEdgeIdentifier() for record in incoming.records), (b'b' * 16, b'c' * 16))

    def test_cursor_anchor_from_another_endpoint_is_stale(self) -> None:
        revision, _ = self.graph._revision()
        wrong_endpoint_key = b'O' + b'z' * 16 + b't' * 16 + b'a' * 16
        cursor = _graph.Graph_Store._cursor(
            b'g' * 16, b'n' * 16, False, None, revision, wrong_endpoint_key)
        response, error = self.service.Invoke(_service.List_Edges_By_Endpoint_Request(
            b'g' * 16, b'n' * 16, None, False, 2, cursor))
        self.assertIsNone(response)
        self.assertEqual(error.reason.code, 'QueryStale')

    def test_cursor_anchor_with_wrong_direction_prefix_is_stale(self) -> None:
        revision, _ = self.graph._revision()
        wrong_direction_key = b'I' + b'n' * 16 + b't' * 16 + b'a' * 16
        cursor = _graph.Graph_Store._cursor(
            b'g' * 16, b'n' * 16, False, None, revision, wrong_direction_key)
        response, error = self.service.Invoke(_service.List_Edges_By_Endpoint_Request(
            b'g' * 16, b'n' * 16, None, False, 2, cursor))
        self.assertIsNone(response)
        self.assertEqual(error.reason.code, 'QueryStale')

    def test_cursor_anchor_with_wrong_edge_type_prefix_is_stale(self) -> None:
        revision, _ = self.graph._revision()
        wrong_type_key = b'O' + b'n' * 16 + self.types[0].identifier + b'a' * 16
        cursor = _graph.Graph_Store._cursor(
            b'g' * 16, b'n' * 16, False, self.types[1].identifier, revision, wrong_type_key)
        response, error = self.service.Invoke(_service.List_Edges_By_Endpoint_Request(
            b'g' * 16, b'n' * 16, self.types[1].identifier, False, 2, cursor))
        self.assertIsNone(response)
        self.assertEqual(error.reason.code, 'QueryStale')

    def test_same_query_unknown_anchor_is_a_seek_position(self) -> None:
        revision, _ = self.graph._revision()
        absent_key = b'O' + b'n' * 16 + b'z' * 16 + b'?' * 16
        cursor = _graph.Graph_Store._cursor(
            b'g' * 16, b'n' * 16, False, None, revision, absent_key)
        response, error = self.service.Invoke(_service.List_Edges_By_Endpoint_Request(
            b'g' * 16, b'n' * 16, None, False, 2, cursor))
        self.assertIsNone(error)
        self.assertEqual(response.records, ())
        self.assertIsNone(response.next_cursor)

    def test_stale_continuation_is_refused_after_a_graph_mutation(self) -> None:
        first, error = self.service.Invoke(_service.List_Edges_By_Endpoint_Request(
            b'g' * 16, b'n' * 16, None, False, 1))
        self.assertIsNone(error)
        extra = _graph.Graph_Edge(self.types[1], b'z' * 16, ())
        self.assertIsNone(self.graph.AddEdge(_graph.Graph_Slice(self.source, extra, self.target)))
        response, error = self.service.Invoke(_service.List_Edges_By_Endpoint_Request(
            b'g' * 16, b'n' * 16, None, False, 1, first.next_cursor))
        self.assertIsNone(response)
        self.assertEqual(error.reason.code, 'QueryStale')

    def test_stale_continuation_wins_over_missing_endpoint_after_node_removal(self) -> None:
        first, error = self.service.Invoke(_service.List_Edges_By_Endpoint_Request(
            b'g' * 16, b'n' * 16, None, False, 1))
        self.assertIsNone(error)
        for identifier in (b'a' * 16, b'b' * 16, b'c' * 16):
            self.assertIsNone(self.graph.RemoveEdge(identifier))
        self.assertIsNone(self.graph.RemoveNode(b'n' * 16))
        response, error = self.service.Invoke(_service.List_Edges_By_Endpoint_Request(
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
        response, error = self.service.Invoke(_service.List_Edges_By_Endpoint_Request(
            b'g' * 16, b'n' * 16, None, False, 2))
        self.assertIsNone(response)
        self.assertIsInstance(error, _service.List_Edges_By_Endpoint_Handler_Error)
        self.assertEqual(error.reason.code, 'QueryStale')

    def test_invalid_limit_uses_the_error_channel(self) -> None:
        response, error = self.service.Invoke(_service.List_Edges_By_Endpoint_Request(
            b'g' * 16, b'n' * 16, None, False, 0))
        self.assertIsNone(response)
        self.assertEqual(error.reason.code, 'QueryLimitInvalid')

    def test_missing_endpoint_uses_the_error_channel(self) -> None:
        response, error = self.service.Invoke(_service.List_Edges_By_Endpoint_Request(
            b'g' * 16, b'?' * 16, None, False, 10))
        self.assertIsNone(response)
        self.assertEqual(error.reason.code, 'NodeNotFound')

if __name__ == '__main__':
    unittest.main()
