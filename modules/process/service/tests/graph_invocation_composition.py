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

_registry = import_module('modules.process.service.primitive.registry')
_graph_service = import_module(
    'modules.math.graph.services.list-edges-by-endpoint.list_edges_by_endpoint')
_graph_registration = _graph_service.List_Edges_By_Endpoint
_graph_registration_api = import_module('modules.math.graph.services.register_services')


class Runtime:

    def __init__(self) -> None:
        self.acquisitions = []

    def AcquireGraph(self, selection):
        self.acquisitions.append(selection)
        return None

    def ReleaseGraph(self, graph):
        return None


class InvocationComposition(unittest.TestCase):

    def test_service_identifier_resolves_the_runtime_in_each_registry(self) -> None:
        first_registry, second_registry = _registry.Registry(), _registry.Registry()
        first_runtime, second_runtime = Runtime(), Runtime()

        _graph_registration_api.register_graph_services(first_registry, first_runtime)
        _graph_registration_api.register_graph_services(second_registry, second_runtime)

        first_handler = first_registry.get_by_id(_graph_registration.SERVICE_IDENTIFIER)
        second_handler = second_registry.get_by_id(_graph_registration.SERVICE_IDENTIFIER)
        self.assertIsNot(first_registry, second_registry)
        self.assertIsNot(first_handler, second_handler)
        self.assertIs(first_handler.graph_runtime, first_runtime)
        self.assertIs(second_handler.graph_runtime, second_runtime)
        self.assertEqual(first_runtime.acquisitions, [])
        self.assertEqual(second_runtime.acquisitions, [])


if __name__ == '__main__':
    unittest.main()
