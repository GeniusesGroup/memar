#!/usr/bin/env python3
# For license and copyright information please see the LEGAL file in the code repository
from __future__ import annotations
import sys
import unittest
import unittest.mock
from importlib import import_module
from pathlib import Path

TOP = next(p for p in Path(__file__).resolve().parents if (p / 'modules-plugable').is_dir() and (p / 'bundles').is_dir())
sys.path.insert(0, str(TOP / 'bundles' / 'memar' / 'services'))
sys.path.insert(1, str(TOP))

service = import_module('modules-plugable.knowledge.label.services.resolve-label-for-subject.resolve_label_for_subject')
spelling = import_module('modules.identity.identifier.spelling')
label_module = import_module('modules.knowledge.label.primitive.label')


class Wiring:
    def __init__(self, graph):
        self.graph = graph
        self.projects = []

    def open_graph(self, project):
        self.projects.append(project)
        return self.graph


class ResolveLabelForSubject(unittest.TestCase):
    def test_the_label_service_opens_its_project_graph_and_returns_the_canonical_identity(self):
        graph = object()
        wiring = Wiring(graph)
        project = TOP
        subject = spelling.text(spelling.fresh())
        canonical = label_module.Label('Implement', spelling.text(spelling.fresh()))
        with unittest.mock.patch.object(service, 'registry_for', return_value=('registry', ('declared',))) as registry_for, unittest.mock.patch.object(service._resolve, 'check', return_value=canonical) as check:
            response, error = service.Resolve_Label_For_Subject(lambda: wiring).Invoke(
                service.Label_Resolve_For_Subject_Request(subject, 'implement', project)
            )
        self.assertIsNone(error)
        self.assertEqual(response.GetLabel(), canonical)
        self.assertEqual(wiring.projects, [project])
        registry_for.assert_called_once_with(project)
        check.assert_called_once_with(graph, spelling.parse(subject), 'registry', 'implement', service._distance, ('declared',), project)

    def test_a_refusal_is_returned_separately_from_the_success_response(self):
        subject = spelling.text(spelling.fresh())
        with unittest.mock.patch.object(service._resolve, 'check', side_effect=SystemExit('not allowed')):
            response, error = service.Resolve_Label_For_Subject(lambda: Wiring(object())).Invoke(
                service.Label_Resolve_For_Subject_Request(subject, 'implement', TOP)
            )
        self.assertIsNone(response)
        self.assertIsInstance(error, service.Label_Resolve_For_Subject_Handler_Error)
        self.assertEqual(str(error), 'not allowed')


if __name__ == '__main__':
    unittest.main(verbosity=2)
