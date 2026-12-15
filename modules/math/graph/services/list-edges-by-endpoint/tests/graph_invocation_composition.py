#!/usr/bin/env python3
# For license and copyright information please see the LEGAL file in the code repository
from __future__ import annotations

TIER = 'unit'
BUDGET_SECONDS = 60

import sys
import unittest
from concurrent.futures import ThreadPoolExecutor
from importlib import import_module
from pathlib import Path
from threading import Barrier

TESTS = Path(__file__).resolve().parent
TOP = next(path for path in TESTS.parents if path.name == 'memar')
if str(TOP) not in sys.path:
    sys.path.insert(0, str(TOP))

_core_tests = import_module('modules.math.graph.tests.core_graph')
_graph = import_module('modules.math.graph.graph')
_composition = import_module('modules.process.service.services.register-service.composition')
_Registration = import_module('modules.process.service.services.register-service.registration').Service_Registration
_register_graph_services = import_module(
    'modules.math.graph.services.register_services').register_graph_services
_graph_service = import_module(
    'modules.math.graph.services.list-edges-by-endpoint.list_edges_by_endpoint')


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


class Runtime:

    def __init__(self, graph, barrier: Barrier) -> None:
        self.graph = graph
        self.barrier = barrier
        self.acquired = []
        self.released = []

    def AcquireGraph(self, selection):
        self.barrier.wait(timeout=2)
        self.acquired.append(selection)
        identifier, given = selection.Get__Graph_Identifier_Selection()
        if given and identifier != self.graph.GetGraphIdentifier():
            raise _graph.Graph_Error('QueryUnavailable', 'selection does not match invocation Graph')
        return self.graph

    def ReleaseGraph(self, graph):
        self.released.append(graph)
        return None


class InvocationComposition(unittest.TestCase):

    def _graph_with_edge(self, graph_identifier: bytes):
        graph, raw, types, type_runtime = _core_tests.graph_fixture(graph_identifier=graph_identifier)
        node_type, edge_type = types[:2]
        source = _graph.Graph_Node(node_type, b'n' * 16)
        target = _graph.Graph_Node(node_type, b'm' * 16)
        self.assertIsNone(graph.AddNode(source))
        self.assertIsNone(graph.AddNode(target))
        edge = _graph.Graph_Edge(edge_type, b'e' * 16, ())
        self.assertIsNone(graph.AddEdge(_graph.Graph_Slice(source, edge, target)))
        return graph

    def test_two_simultaneous_graph_invocations_use_and_release_only_their_own_binding(self) -> None:
        first_graph = self._graph_with_edge(b'1' * 16)
        second_graph = self._graph_with_edge(b'2' * 16)
        barrier = Barrier(2)
        first_runtime, second_runtime = Runtime(first_graph, barrier), Runtime(second_graph, barrier)
        first_scope, second_scope = _composition.new_service_scope(), _composition.new_service_scope()
        service_id = b'S' * 16
        request_type, response_type, error_type = (
            TypeValue(b'Q' * 16), TypeValue(b'P' * 16), TypeValue(b'E' * 16))
        metadata = _Registration(service_id, 'read', request_type, response_type, error_type)
        _register_graph_services(first_scope.registrar, first_runtime, metadata)
        _register_graph_services(second_scope.registrar, second_runtime, metadata)

        def invoke(scope, graph):
            service = scope.registry.get_by_id(service_id)
            if service is None:
                return None, LookupError('Graph Service was not registered in this invocation scope')
            value = _graph_service.List_Edges_By_Endpoint_Request(
                graph.GetGraphIdentifier(), b'n' * 16, None, False, 8)
            request = TypedRequest(request_type.type_id, value)
            return service.HandleIncoming(object(), request) if graph is second_graph else service.Invoke(request)

        with ThreadPoolExecutor(max_workers=2) as workers:
            first_future = workers.submit(invoke, first_scope, first_graph)
            second_future = workers.submit(invoke, second_scope, second_graph)
            first_response, first_error = first_future.result(timeout=10)
            second_response, second_error = second_future.result(timeout=10)

        self.assertIsNone(first_error)
        self.assertIsNone(second_error)
        self.assertEqual(len(first_response.records), 1)
        self.assertEqual(len(second_response.records), 1)
        self.assertEqual(first_runtime.acquired[0].Get__Graph_Identifier_Selection(), (b'1' * 16, True))
        self.assertEqual(second_runtime.acquired[0].Get__Graph_Identifier_Selection(), (b'2' * 16, True))
        self.assertEqual(first_runtime.released, [first_graph])
        self.assertEqual(second_runtime.released, [second_graph])


if __name__ == '__main__':
    unittest.main()
