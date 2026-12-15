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
TOP = next(path for path in TESTS.parents if path.name == 'memar')
if str(TOP) not in sys.path:
    sys.path.insert(0, str(TOP))

_core_tests = import_module('modules.math.graph.tests.core_graph')
_graph = import_module('modules.math.graph.graph')
_registry = import_module('modules.process.service.services.register-service.registry')
_composition = import_module('modules.process.service.services.register-service.composition')
_Registration = import_module('modules.process.service.services.register-service.registration').Service_Registration
_service = import_module('modules.math.graph.services.list-edges-by-endpoint.list_edges_by_endpoint')


class TypeValue:

    def __init__(self, type_id: bytes) -> None:
        self.type_id = type_id

    def GetTypeIdentifier(self) -> bytes:
        return self.type_id


class TypedRequest:

    def __init__(self, type_id: bytes, value: object) -> None:
        self._type_id = type_id
        self.value = value

    def GetTypeIdentifier(self) -> bytes:
        return self._type_id



class InvocationRuntime:

    def __init__(self, graph) -> None:
        self.graph = graph
        self.acquired = []
        self.released = []
        self.acquire_error = None
        self.release_error = None

    def AcquireGraph(self, selection):
        if self.acquire_error is not None:
            raise self.acquire_error
        self.acquired.append(selection)
        identifier, given = selection.Get__Graph_Identifier_Selection()
        if given and identifier != self.graph.GetGraphIdentifier():
            raise _graph.Graph_Error('QueryUnavailable', 'selection does not match invocation Graph')
        return self.graph

    def ReleaseGraph(self, graph):
        self.released.append(graph)
        if self.release_error is not None:
            raise self.release_error
        return None


class ListEdgesInvocationRuntime(unittest.TestCase):

    def setUp(self) -> None:
        self.graph, self.raw, self.types, self.type_runtime = _core_tests.graph_fixture()
        self.node_type, self.edge_type = self.types[:2]
        self.endpoint = _graph.Graph_Node(self.node_type, b'n' * 16)
        self.target = _graph.Graph_Node(self.node_type, b'm' * 16)
        self.assertIsNone(self.graph.AddNode(self.endpoint))
        self.assertIsNone(self.graph.AddNode(self.target))
        edge = _graph.Graph_Edge(self.edge_type, b'e' * 16, ())
        self.assertIsNone(self.graph.AddEdge(_graph.Graph_Slice(self.endpoint, edge, self.target)))
        self.runtime = InvocationRuntime(self.graph)
        self.service = _service.List_Edges_By_Endpoint(graph_runtime=self.runtime)

    def request(self, graph_identifier=b'g' * 16, endpoint_identifier=b'n' * 16):
        return _service.List_Edges_By_Endpoint_Request(
            graph_identifier, endpoint_identifier, None, False, 8)

    def test_acquires_selected_graph_queries_and_releases_once(self) -> None:
        request = self.request()
        response, error = self.service.Invoke(request)
        self.assertIsNone(error)
        self.assertEqual(len(response.records), 1)
        self.assertEqual(
            self.runtime.acquired[0].Get__Graph_Identifier_Selection(),
            request.GetGraphIdentifierSelection())
        self.assertEqual(self.runtime.released, [self.graph])

    def test_omitted_graph_selection_uses_the_bound_graph(self) -> None:
        response, error = self.service.Invoke(self.request(graph_identifier=None))
        self.assertIsNone(error)
        self.assertEqual(len(response.records), 1)
        self.assertEqual(self.runtime.released, [self.graph])

    def test_selection_mismatch_refuses_before_using_or_releasing_a_graph(self) -> None:
        response, error = self.service.Invoke(self.request(graph_identifier=b'z' * 16))
        self.assertIsNone(response)
        self.assertEqual(error.reason.code, 'QueryUnavailable')
        self.assertEqual(self.runtime.released, [])

    def test_releases_graph_after_query_error(self) -> None:
        response, error = self.service.Invoke(self.request(endpoint_identifier=b'x' * 16))
        self.assertIsNone(response)
        self.assertEqual(error.reason.code, 'NodeNotFound')
        self.assertEqual(self.runtime.released, [self.graph])

    def test_release_failure_prevents_success_response(self) -> None:
        self.runtime.release_error = _graph.Graph_Error('QueryUnavailable', 'release failed')
        response, error = self.service.Invoke(self.request())
        self.assertIsNone(response)
        self.assertEqual(error.reason.code, 'QueryUnavailable')
        self.assertEqual(self.runtime.released, [self.graph])

    def test_release_failure_takes_precedence_after_query_failure(self) -> None:
        self.runtime.release_error = _graph.Graph_Error('QueryUnavailable', 'release failed')
        response, error = self.service.Invoke(self.request(endpoint_identifier=b'x' * 16))
        self.assertIsNone(response)
        self.assertEqual(error.reason.code, 'QueryUnavailable')
        self.assertEqual(self.runtime.released, [self.graph])

    def test_acquire_failure_does_not_release_or_return_partial_response(self) -> None:
        self.runtime.acquire_error = _graph.Graph_Error('QueryUnavailable', 'no invocation Graph')
        response, error = self.service.Invoke(self.request())
        self.assertIsNone(response)
        self.assertEqual(error.reason.code, 'QueryUnavailable')
        self.assertEqual(self.runtime.released, [])

    def test_graph_consumer_invokes_the_registered_endpoint_with_its_graph_binding(self) -> None:
        scope = _composition.new_service_scope()
        register_graph_services = import_module(
            'modules.math.graph.services.register_services').register_graph_services
        service_id = b'S' * 16
        request_type = TypeValue(b'Q' * 16)
        response_type = TypeValue(b'P' * 16)
        metadata = _Registration(
            service_id, 'read', request_type, response_type, TypeValue(b'E' * 16))

        service = register_graph_services(scope.registrar, self.runtime, metadata)
        registered = scope.registry.get_by_id(service_id)
        self.assertIs(registered, service)

        response, error = registered.Invoke(TypedRequest(request_type.type_id, self.request()))

        self.assertIsNone(error)
        self.assertEqual(response.GetTypeIdentifier(), response_type.type_id)
        self.assertEqual(len(response.records), 1)
        self.assertIs(self.runtime.released[-1], self.graph)


if __name__ == '__main__':
    unittest.main()
