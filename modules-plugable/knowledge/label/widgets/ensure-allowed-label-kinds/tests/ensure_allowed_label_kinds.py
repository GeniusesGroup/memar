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

widget = import_module('modules-plugable.knowledge.label.widgets.ensure-allowed-label-kinds.ensure_allowed_label_kinds')
declared = import_module('modules.knowledge.label.primitive.declared_label').DeclaredLabel
label_services = import_module('modules-plugable.knowledge.label.services.register_services')


class AllowRecorder:
    def __init__(self):
        self.calls = []

    def Invoke(self, **kwargs):
        self.calls.append(kwargs)


class EnsureAllowedLabelKinds(unittest.TestCase):
    def test_the_widget_operation_is_registered_as_a_label_service(self):
        class Registry:
            def __init__(self):
                self.items = {}

            def register(self, service):
                self.items[service.GetServiceIdentifier()] = service

        registry = Registry()
        label_services.register_services(registry, opener=lambda: object())
        self.assertIsInstance(registry.items[widget.SERVICE_IDENTIFIER], widget.Ensure_Allowed_Label_Kinds)

    def test_the_label_widget_ensures_each_declared_kind_through_allow_label(self):
        first = type('FirstKind', (), {'id': 'label-kind-1'})
        second = type('SecondKind', (), {'id': 'label-kind-2'})
        allow = AllowRecorder()
        subject = '20261126-T170000.812693089Z-BE809260FC143028'
        project = TOP
        with unittest.mock.patch.object(declared, 'ensure_under') as ensure_under, unittest.mock.patch.object(declared, 'having', return_value=(first, second)) as having, unittest.mock.patch.object(widget._allow, 'Allow_Label', return_value=allow) as allow_label:
            response, error = widget.Ensure_Allowed_Label_Kinds(lambda: object()).Invoke(
                widget.Ensure_Allowed_Label_Kinds_Request(subject, project)
            )
        self.assertIsNone(error)
        self.assertIsInstance(response, widget.Ensure_Allowed_Label_Kinds_Response)
        ensure_under.assert_called_once_with('modules')
        having.assert_called_once_with(widget._label_kind)
        allow_label.assert_called_once()
        self.assertEqual(allow.calls, [
            {'thing': subject, 'word': 'label-kind-1', 'project': project},
            {'thing': subject, 'word': 'label-kind-2', 'project': project},
        ])

    def test_an_allow_refusal_is_returned_separately_from_the_success_response(self):
        class RefusingAllow:
            def Invoke(self, **kwargs):
                raise SystemExit('policy write refused')

        with unittest.mock.patch.object(declared, 'ensure_under'), unittest.mock.patch.object(declared, 'having', return_value=(type('Kind', (), {'id': 'kind'}),)), unittest.mock.patch.object(widget._allow, 'Allow_Label', return_value=RefusingAllow()):
            response, error = widget.Ensure_Allowed_Label_Kinds(lambda: object()).Invoke(
                widget.Ensure_Allowed_Label_Kinds_Request('20261126-T170000.812693089Z-BE809260FC143028', TOP)
            )
        self.assertIsNone(response)
        self.assertIsInstance(error, widget.Ensure_Allowed_Label_Kinds_Handler_Error)
        self.assertEqual(str(error), 'policy write refused')


if __name__ == '__main__':
    unittest.main(verbosity=2)
