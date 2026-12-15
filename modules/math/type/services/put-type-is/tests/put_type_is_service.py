#!/usr/bin/env python3
# For license and copyright information please see the LEGAL file in the code repository
from __future__ import annotations

TIER = 'unit'
BUDGET_SECONDS = 30

import sys
import unittest
from concurrent.futures import ThreadPoolExecutor
from importlib import import_module
from pathlib import Path
from threading import Barrier

TOP = next(path for path in Path(__file__).resolve().parents if (path / 'modules').is_dir())
sys.path.insert(0, str(TOP))
sys.dont_write_bytecode = True

service_module = import_module('modules.math.type.services.put-type-is.put_type_is')
service_composition = import_module('modules.math.type.services.register_services')
process_composition = import_module('modules.process.service.services.register-service.composition')
Service_Registration = import_module(
    'modules.process.service.services.register-service.registration'
).Service_Registration
Process_Error = import_module('modules.process.error.error').Error


class Graph:
    layout = 'test-layout'

    def __init__(self, identifier: bytes) -> None:
        self.identifier = identifier
        self.writes = []

    def GetGraphIdentifier(self):
        return self.identifier

    def put_edge(self, edge):
        self.writes.append(edge)
        return b'edge'


class Runtime:

    def __init__(self, graph, barrier=None) -> None:
        self.graph = graph
        self.barrier = barrier
        self.acquired = []
        self.released = []

    def AcquireGraph(self, selection):
        if self.barrier is not None:
            self.barrier.wait(timeout=2)
        self.acquired.append(selection.Get__Graph_Identifier_Selection())
        identifier, given = selection.Get__Graph_Identifier_Selection()
        if given and identifier != self.graph.GetGraphIdentifier():
            raise RuntimeError('wrong Graph selected')
        return self.graph

    def ReleaseGraph(self, graph):
        self.released.append(graph)
        return None


class PutTypeIsService(unittest.TestCase):

    def test_service_request_and_response_have_distinct_stable_type_identifiers(self) -> None:
        request = service_module.Put_Type_Is_Request(None, b'n' * 16, b't' * 16)
        response = service_module.Put_Type_Is_Response()
        service = service_module.Put_Type_Is()
        identifiers = {
            service.GetTypeIdentifier(),
            request.GetTypeIdentifier(),
            response.GetTypeIdentifier(),
        }
        self.assertEqual(len(identifiers), 3)
        self.assertEqual(request.GetTypeIdentifier(), service_module.REQUEST_TYPE_IDENTIFIER)
        self.assertEqual(response.GetTypeIdentifier(), service_module.RESPONSE_TYPE_IDENTIFIER)

    def test_acquires_and_releases_the_selected_graph(self) -> None:
        graph = Graph(b'g' * 16)
        runtime = Runtime(graph)
        service = service_module.Put_Type_Is(runtime)

        response, error = service.Invoke(service_module.Put_Type_Is_Request(b'g' * 16, b'n' * 16, b't' * 16))

        self.assertIsNone(error)
        self.assertIsInstance(response, service_module.Put_Type_Is_Response)
        self.assertEqual(runtime.acquired, [(b'g' * 16, True)])
        self.assertEqual(runtime.released, [graph])
        self.assertEqual(len(graph.writes), 1)

    def test_unbound_service_fails_closed(self) -> None:
        response, error = service_module.Put_Type_Is().Invoke(
            service_module.Put_Type_Is_Request(None, b'n' * 16, b't' * 16))

        self.assertIsNone(response)
        self.assertEqual(error.code, 'QueryUnavailable')

    def test_registered_type_service_keeps_two_simultaneous_graph_scopes_separate(self) -> None:
        first_graph, second_graph = Graph(b'a' * 16), Graph(b'b' * 16)
        barrier = Barrier(2)
        first_runtime, second_runtime = Runtime(first_graph, barrier), Runtime(second_graph, barrier)
        first_scope, second_scope = process_composition.new_service_scope(), process_composition.new_service_scope()
        registration = Service_Registration(
            service_module.SERVICE_IDENTIFIER, service_module.ACTION_TYPE,
            service_module.REQUEST_TYPE_IDENTIFIER, service_module.RESPONSE_TYPE_IDENTIFIER,
            Process_Error,
        )
        service_composition.register_type_service(first_scope.registrar, first_runtime, registration)
        service_composition.register_type_service(second_scope.registrar, second_runtime, registration)

        def invoke(scope, graph):
            service = scope.registry.get_by_id(service_module.SERVICE_IDENTIFIER)
            if service is None:
                return None, LookupError('Type Service was not registered in this scope')
            request = service_module.Put_Type_Is_Request(graph.GetGraphIdentifier(), b'n' * 16, b't' * 16)
            return service.Invoke(request)

        with ThreadPoolExecutor(max_workers=2) as workers:
            first = workers.submit(invoke, first_scope, first_graph)
            second = workers.submit(invoke, second_scope, second_graph)
            first_response, first_error = first.result(timeout=5)
            second_response, second_error = second.result(timeout=5)

        self.assertIsNone(first_error)
        self.assertIsNone(second_error)
        self.assertIsInstance(first_response, service_module.Put_Type_Is_Response)
        self.assertIsInstance(second_response, service_module.Put_Type_Is_Response)
        self.assertEqual(first_runtime.acquired, [(b'a' * 16, True)])
        self.assertEqual(second_runtime.acquired, [(b'b' * 16, True)])
        self.assertEqual(first_runtime.released, [first_graph])
        self.assertEqual(second_runtime.released, [second_graph])
        self.assertEqual(len(first_graph.writes), 1)
        self.assertEqual(len(second_graph.writes), 1)


if __name__ == '__main__':
    unittest.main()
