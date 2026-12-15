#!/usr/bin/env python3
# For license and copyright information please see the LEGAL file in the code repository
from __future__ import annotations
from modules.identity.identifier.spelling import fresh, parse, text
import sys
import unittest
from pathlib import Path
from importlib import import_module
from pathlib import Path

BUDGET_SECONDS = 20
TOP = next(p for p in Path(__file__).resolve().parents if (p / 'modules-plugable').is_dir() and (p / 'bundles').is_dir())
sys.path.insert(0, str(TOP / 'bundles' / 'memar' / 'services'))
sys.path.insert(1, str(TOP))

graph_module = import_module('modules-plugable.math.graph.graph')
memory_module = import_module('modules.computer.memory.volatile.volatile')
accepted = import_module('modules-plugable.knowledge.label.services.accepted-labels.accepted-labels')
allow = import_module('modules-plugable.knowledge.label.services.allow-label.allow-label')
store = import_module('modules.computer.memory.store.protocol.store')
errors = import_module('modules-plugable.knowledge.label.services.graph_errors')
service_registry = import_module('modules-plugable.knowledge.label.services.register_services')


class AllowLabel(unittest.TestCase):
    def test_allowing_a_label_is_visible_from_the_subject(self):
        graph = graph_module.Graph_Store(memory_module.Volatile(), graph_module.LAYOUT_COMPACT)
        subject, label = fresh(), fresh()
        allow.allow(graph, label, subject)
        self.assertEqual(accepted.read(graph, subject), (label,))

    def test_a_failed_graph_write_is_not_reported_as_success(self):
        class FailedGraph:
            layout = graph_module.LAYOUT_COMPACT
            def put_edge(self, edge):
                return store.Unavailable(None)
        with self.assertRaises(errors.GraphLabel_Error_Refused):
            allow.allow(FailedGraph(), fresh(), fresh())

    def test_the_registered_label_service_writes_policy_for_an_identifier(self):
        from modules.knowledge.label.primitive.declared_label import DeclaredLabel
        class Label_TestAllowed(DeclaredLabel):
            title = 'test-allowed-policy'
            id = '20240518-T192941.672002739Z-8C2A7F34BCDD1003'
        graph = graph_module.Graph_Store(memory_module.Volatile(), graph_module.LAYOUT_COMPACT)
        subject = fresh()
        class Wiring:
            def open_graph(self, project):
                return graph
            def title_of_project(self, project):
                return lambda identifier: Label_TestAllowed.title if identifier == Label_TestAllowed.id else None
        class Services:
            def __init__(self):
                self.items = {}
            def register(self, service):
                self.items[service.GetServiceIdentifier()] = service
        services = Services()
        service_registry.register_services(services, opener=lambda: Wiring())
        instance = services.items[import_module('modules-plugable.knowledge.label.services.allow-label.allow-label').SERVICE_IDENTIFIER]
        instance.Invoke(thing=text(subject), word=Label_TestAllowed.title, project=Path('.'))
        self.assertEqual(accepted.read(graph, subject), (parse(Label_TestAllowed.id),))


if __name__ == '__main__':
    unittest.main(verbosity=2)
