#!/usr/bin/env python3
# For license and copyright information please see the LEGAL file in the code repository
from __future__ import annotations
TIER = 'unit'
BUDGET_SECONDS = 60
import sys
import unittest
from unittest import mock
from importlib import import_module
from pathlib import Path
TESTS = Path(__file__).resolve().parent
TOP = next(p for p in TESTS.parents if p.name == 'memar')
if str(TOP) not in sys.path:
    sys.path.insert(0, str(TOP))
_graph_tests = import_module('modules.math.graph.tests.core_graph')
_graph = import_module('modules.math.graph.graph')
_store_catalog = import_module('modules.computer.memory.store.catalog')
_volatile = import_module('modules.computer.memory.volatile.volatile')
_spelling = import_module('modules.identity.identifier.spelling')
_type_is = import_module('modules.math.type.labels.type_is')
_classifies = import_module('modules.math.type.labels.classifies')
_service = import_module('modules.math.type.services.list-identifiers-by-type-is.list_identifiers_by_type_is')

TYPE_IS = _spelling.parse(_type_is.Label_Type_Is.id)
CLASSIFIES = _spelling.parse(_classifies.Label_Classifies.id)


class ListIdentifiersByTypeIs(unittest.TestCase):

    def setUp(self) -> None:
        self.node_type = _graph_tests.Type_Value(b't' * 16)
        self.type_is_type = _graph_tests.Type_Value(TYPE_IS)
        self.classifies_type = _graph_tests.Type_Value(CLASSIFIES)
        raw = _volatile.Volatile()
        self.graph = _graph.Graph_Store(
            _store_catalog.Store_Catalog(raw), b'g' * 16,
            _graph_tests.Runtime_Bindings(self.node_type, self.type_is_type, self.classifies_type),
        )
        self.nodes = {}
        self.type_id = b'T' * 16
        self.other_type_id = b'U' * 16
        self._add_node(self.type_id)
        self._add_node(self.other_type_id)
        self.subjects = (b'a' * 16, b'b' * 16, b'c' * 16)
        for subject in self.subjects:
            self._add_node(subject)
        for edge_id, subject in zip((b'1' * 16, b'2' * 16, b'3' * 16), self.subjects):
            self._put_type_is(edge_id, subject, self.type_id)
        self._add_node(b'd' * 16)
        self._put_type_is(b'4' * 16, b'd' * 16, self.other_type_id)
        self.service = _service.List_Identifiers_By_Type_Is(self.graph)

    def _add_node(self, identifier: bytes) -> None:
        node = _graph.Graph_Node(self.node_type, identifier)
        self.assertIsNone(self.graph.AddNode(node))
        self.nodes[identifier] = node

    def _put_type_is(self, edge_id: bytes, subject: bytes, type_id: bytes) -> None:
        typed = self.nodes[type_id]
        node = self.nodes[subject]
        classifies = _graph.Graph_Edge(self.classifies_type, edge_id, ())
        self.assertIsNone(self.graph.AddEdge(_graph.Graph_Slice(typed, classifies, node)))
        reverse = _graph.Graph_Edge(self.type_is_type, bytes([edge_id[0] + 10]) * 16, ())
        self.assertIsNone(self.graph.AddEdge(_graph.Graph_Slice(node, reverse, typed)))

    def _request(self, type_id: bytes, limit: int, cursor: bytes | None=None):
        return _service.List_Identifiers_By_Type_Is_Request(self.graph.GetGraphIdentifier(), type_id, limit, cursor)

    def test_pages_only_identifiers_in_stable_classifies_index_order(self) -> None:
        first, error = self.service.Invoke(self._request(self.type_id, 2))
        self.assertIsNone(error)
        self.assertEqual(first.identifiers, self.subjects[:2])
        self.assertIsNotNone(first.next_cursor)
        second, error = self.service.Invoke(self._request(self.type_id, 2, first.next_cursor))
        self.assertIsNone(error)
        self.assertEqual(second.identifiers, (self.subjects[2],))
        self.assertIsNone(second.next_cursor)
        self.assertNotIn('edge', first.__dict__)

    def test_type_identifier_restricts_the_query(self) -> None:
        page, error = self.service.Invoke(self._request(self.other_type_id, 10))
        self.assertIsNone(error)
        self.assertEqual(page.identifiers, (b'd' * 16,))

    def test_cursor_is_bound_to_the_type_query(self) -> None:
        first, error = self.service.Invoke(self._request(self.type_id, 1))
        self.assertIsNone(error)
        page, error = self.service.Invoke(self._request(self.other_type_id, 1, first.next_cursor))
        self.assertIsNone(page)
        self.assertEqual(error.code, 'QueryStale')

    def test_graph_identifier_restricts_the_relation_scope(self) -> None:
        request = _service.List_Identifiers_By_Type_Is_Request(b'h' * 16, self.type_id, 1)
        page, error = self.service.Invoke(request)
        self.assertIsNone(page)
        self.assertEqual(error.code, 'QueryStale')

    def test_stale_continuation_is_refused_after_graph_mutation(self) -> None:
        first, error = self.service.Invoke(self._request(self.type_id, 1))
        self.assertIsNone(error)
        self._add_node(b'z' * 16)
        self._put_type_is(b'z' * 16, b'z' * 16, self.type_id)
        page, error = self.service.Invoke(self._request(self.type_id, 1, first.next_cursor))
        self.assertIsNone(page)
        self.assertEqual(error.code, 'QueryStale')

    def test_graph_change_during_page_assembly_is_refused(self) -> None:
        original_list = self.graph._store.list
        changed = False

        def mutate_after_list(*args, **kwargs):
            nonlocal changed
            result = original_list(*args, **kwargs)
            if not changed:
                changed = True
                self._add_node(b'z' * 16)
            return result

        self.graph._store.list = mutate_after_list
        page, error = self.service.Invoke(self._request(self.type_id, 2))
        self.assertIsNone(page)
        self.assertEqual(error.code, 'QueryStale')

    def test_absent_type_endpoint_returns_empty_terminal_first_page(self) -> None:
        page, error = self.service.Invoke(self._request(b'?' * 16, 10))
        self.assertIsNone(error)
        self.assertEqual(page.identifiers, ())
        self.assertIsNone(page.next_cursor)

    def test_invalid_limit_uses_type_error_channel(self) -> None:
        page, error = self.service.Invoke(self._request(self.type_id, 257))
        self.assertIsNone(page)
        self.assertEqual(error.code, 'QueryLimitInvalid')

    def test_invalid_identifiers_use_type_error_channel(self) -> None:
        request = _service.List_Identifiers_By_Type_Is_Request(self.graph.GetGraphIdentifier(), b'bad', 1)
        page, error = self.service.Invoke(request)
        self.assertIsNone(page)
        self.assertEqual(error.code, 'QueryInvalid')

    def test_type_service_is_registered_with_a_graph_opener(self) -> None:
        close_calls = []
        self.graph.close = lambda: close_calls.append(True)
        composition = import_module('modules.process.service.composition')
        composition.reset_for_tests()
        self.addCleanup(composition.reset_for_tests)
        register_type = import_module('modules.math.type.services.register_services').register_services
        with mock.patch.object(composition, 'register_defaults', side_effect=lambda services, graph_opener: register_type(services, graph_opener)):
            registry = composition.process_services(graph_opener=lambda graph_identifier: self.graph)
        service = registry.get_by_id(_service.SERVICE_IDENTIFIER)
        self.assertIsInstance(service, _service.List_Identifiers_By_Type_Is)
        page, error = service.Invoke(self._request(self.type_id, 2))
        self.assertIsNone(error)
        self.assertEqual(page.identifiers, self.subjects[:2])
        self.assertEqual(close_calls, [True])

    def test_failed_graph_capability_uses_type_owned_unavailable_error(self) -> None:
        class FailedGraph:
            def ListEdgesByEndpoint(self, *args, **kwargs):
                raise _graph.Graph_Error('StoreUnavailable', 'test failure')

        service = _service.List_Identifiers_By_Type_Is(FailedGraph())
        page, error = service.Invoke(self._request(self.type_id, 1))
        self.assertIsNone(page)
        self.assertEqual(error.code, 'QueryUnavailable')


if __name__ == '__main__':
    unittest.main()
