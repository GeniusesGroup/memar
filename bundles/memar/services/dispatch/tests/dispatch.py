#!/usr/bin/env python3
# For license and copyright information please see the LEGAL file in the code repository

from __future__ import annotations


import io
import json
import os
import sys
import tempfile
import threading
import unittest
from pathlib import Path

BUDGET_SECONDS = 30

TESTS = Path(__file__).resolve().parent
TOP = next(parent for parent in TESTS.parents if (parent / 'modules-plugable').is_dir() and (parent / 'bundles').is_dir())
if str(TOP) not in sys.path:
    sys.path.insert(0, str(TOP))
SERVICES = TOP / 'bundles' / 'memar' / 'services'
if str(SERVICES) not in sys.path:
    sys.path.insert(0, str(SERVICES))
from modules.process.scheduler.primitive.weight import Weight_Normal


def _probe_run(args) -> int:
    args.context.stdout.write(getattr(args, 'word', ''))
    return 0


def _boom(args) -> int:
    raise SystemExit('gone')


class DispatchRunsWithoutArgv(unittest.TestCase):

    def test_call_runs_named_refs_and_returns_answer(self) -> None:
        from bundles.memar.services.dispatch import dispatch

        with tempfile.TemporaryDirectory() as folder:
            call = {
                'fields': {'word': 'hello'},
                'runs': [f'{__name__}:_probe_run'],
                'cwd': folder,
                'env': dict(os.environ),
                'stdin': '',
            }
            answer = dispatch.handle(call)
        self.assertEqual(answer['status'], 0)
        self.assertEqual(answer['stdout'], 'hello')
        self.assertEqual(answer['stderr'], '')

    def test_refuses_argv_key(self) -> None:
        from bundles.memar.services.dispatch import dispatch

        with self.assertRaises(dispatch.Refused):
            dispatch.handle({'argv': ['task', 'list'], 'fields': {}, 'runs': [], 'cwd': os.getcwd(), 'env': {}, 'stdin': ''})

    def test_system_exit_becomes_status_not_a_crash(self) -> None:
        from bundles.memar.services.dispatch import dispatch

        with tempfile.TemporaryDirectory() as folder:
            answer = dispatch.handle({
                'fields': {},
                'runs': [f'{__name__}:_boom'],
                'cwd': folder,
                'env': dict(os.environ),
                'stdin': '',
            })
        self.assertEqual(answer['status'], 1)
        self.assertIn('gone', answer['stderr'])

    def test_invocation_receives_its_explicit_immutable_context(self) -> None:
        from bundles.memar.services.dispatch import dispatch

        seen = []

        def probe(args):
            seen.append(args.context)
            print(args.context.stdin.read(), file=args.context.stdout)
            return 0

        with tempfile.TemporaryDirectory() as folder:
            call = {'fields': {}, 'runs': ['probe:run'], 'cwd': folder,
                    'env': {'ONLY_THIS_CALL': 'yes'}, 'stdin': 'payload',
                    'identity': 'request-1', 'session': 'session-a'}
            from unittest.mock import patch
            with patch.object(dispatch, '_load_run', return_value=probe):
                answer = dispatch.handle(call)
        self.assertEqual(answer['stdout'].replace('\r\n', '\n'), 'payload\n')
        context = seen[0]
        self.assertEqual((context.cwd, context.env['ONLY_THIS_CALL'], context.identity, context.session),
                         (folder, 'yes', None, 'session-a'))
        self.assertFalse(context.cancellation.is_set())
        with self.assertRaises(TypeError):
            context.env['ONLY_THIS_CALL'] = 'changed'


class ConcurrentInvocationsHaveIndependentContext(unittest.TestCase):

    def test_each_invocation_keeps_its_folder_environment_input_and_output(self) -> None:
        from bundles.memar.services.dispatch import dispatch
        from unittest.mock import patch

        answers = {}
        failures = []
        original_folder = os.getcwd()
        original_environment = dict(os.environ)
        original_streams = (sys.stdin, sys.stdout, sys.stderr)
        overlap = threading.Barrier(2)

        def probe(args):
            overlap.wait(timeout=5)
            args.context.stdout.write(json.dumps({
                'label': args.label,
                'cwd': args.context.cwd,
                'env': args.context.env.get('MEMAR_DISPATCH_PROBE'),
                'stdin': args.context.stdin.read(),
            }))
            return 0

        with tempfile.TemporaryDirectory() as first, tempfile.TemporaryDirectory() as second:
            calls = {
                'first': {'fields': {'label': 'first'}, 'runs': ['probe:run'], 'cwd': first,
                          'env': {**original_environment, 'MEMAR_DISPATCH_PROBE': 'first'}, 'stdin': 'input-first'},
                'second': {'fields': {'label': 'second'}, 'runs': ['probe:run'], 'cwd': second,
                           'env': {**original_environment, 'MEMAR_DISPATCH_PROBE': 'second'}, 'stdin': 'input-second'},
            }

            def invoke(label):
                try:
                    answers[label] = dispatch.handle(calls[label])
                except Exception as failure:
                    failures.append(failure)

            with patch.object(dispatch, '_load_run', return_value=probe):
                threads = [threading.Thread(target=invoke, args=(label,)) for label in ('first', 'second')]
                for thread in threads:
                    thread.start()
                for thread in threads:
                    thread.join(timeout=10)
                self.assertFalse(any(thread.is_alive() for thread in threads), 'invocations did not finish')

        self.assertEqual(failures, [])
        self.assertEqual(os.getcwd(), original_folder)
        self.assertEqual(dict(os.environ), original_environment)
        self.assertEqual((sys.stdin, sys.stdout, sys.stderr), original_streams)
        self.assertEqual(set(answers), {'first', 'second'})
        for label in ('first', 'second'):
            with self.subTest(label=label):
                answer = answers[label]
                self.assertEqual(answer['status'], 0)
                self.assertEqual(answer['stderr'], '')
                observed = json.loads(answer['stdout'])
                self.assertEqual(observed, {
                    'label': label,
                    'cwd': calls[label]['cwd'],
                    'env': label,
                    'stdin': f'input-{label}',
                })


class AdmittedRegistrationInvocation(unittest.TestCase):

    def setUp(self) -> None:
        from bundles.memar.services.dispatch import dispatch

        self.dispatch = dispatch
        self.request = object()
        self.identity = object()
        self.gate_requests = []
        self.invocations = []

        class RegisteredService:
            def GetWeight(inner_self):
                return Weight_Normal

            def Invoke(inner_self, request):
                self.invocations.append(request)
                return 'response', None

        self.service = RegisteredService()

        class Registration:
            def GetServiceIdentifier(inner_self):
                return b'S' * 16

            def GetWeight(inner_self):
                return Weight_Normal

            def GetActionType(inner_self):
                return 'write'

        class Selected:
            def GetServiceRegistration(inner_self):
                return Registration()

            def GetService(inner_self):
                return self.service

        self.selected = Selected()

        class GateResponse:
            def IsAdmitted(inner_self):
                return True

        class Gate:
            def GetWeight(inner_self):
                return Weight_Normal

            def __init__(inner_self, response=None, error=None):
                inner_self.response = response
                inner_self.error = error

            def Invoke(inner_self, request):
                self.gate_requests.append(request)
                return inner_self.response, inner_self.error

        self.response = GateResponse()
        self.gate = Gate(response=self.response)

    def test_admission_uses_selected_metadata_and_invokes_that_service_and_request(self) -> None:
        def make_request(request, identity, service_identifier, action_type):
            return request, identity, service_identifier, action_type

        answer, error = self.dispatch.invoke_admitted_registration(
            self.selected, self.request, self.identity,
            admission_request=make_request, admission_service=self.gate)

        self.assertEqual(self.gate_requests, [(self.request, self.identity, b'S' * 16, 'write')])
        self.assertIsNone(error)
        self.assertEqual(answer, 'response')
        self.assertEqual(self.invocations, [self.request])

    def test_registry_selection_remains_bound_when_registration_changes_during_admission(self) -> None:
        from importlib import import_module

        registry = import_module('modules.process.service.services.register-service.registry').Registry()
        registration = import_module('modules.process.service.services.register-service.registration').Service_Registration
        get_service = import_module('modules.process.service.services.get-service.get_service').Get_Service
        identifier = b'S' * 16
        calls = []

        class Service:
            def __init__(inner_self, label):
                inner_self.label = label

            def GetServiceIdentifier(inner_self):
                return identifier

            def GetTypeIdentifier(inner_self):
                return inner_self.GetServiceIdentifier()

            def GetWeight(inner_self):
                return Weight_Normal

            def GetActionType(inner_self):
                return 'write'

            def Invoke(inner_self, request):
                calls.append((inner_self.label, request))
                return inner_self.label, None

        metadata = registration(identifier, 'write', 'request', 'response', 'error')
        first, replacement = Service('first'), Service('replacement')
        registry.register_typed(metadata, first)
        lookup = get_service(registry, 'response-type', 'codec', lambda service, info: (service, info))
        selected, error = lookup.Invoke(type('Request', (), {'GetServiceIdentifier': lambda _: identifier})())
        self.assertIsNone(error)

        class ReplacingGate:
            def GetWeight(inner_self):
                return Weight_Normal

            def Invoke(inner_self, request):
                registry.delete(first)
                registry.register_typed(metadata, replacement)
                return self.response, None

        answer, error = self.dispatch.invoke_admitted_registration(
            selected, self.request, self.identity,
            admission_request=lambda *values: values, admission_service=ReplacingGate())
        self.assertIsNone(error)
        self.assertEqual(answer, 'first')
        self.assertEqual(calls, [('first', self.request)])
        self.assertIs(registry.get_by_id(identifier), replacement)

    def test_admission_and_selected_service_use_their_own_registered_weights(self):
        from modules.process.scheduler.primitive.invocation import current_weight, use_scheduler
        from modules.process.scheduler.primitive.weight import Weight_TimeSensitive

        seen = []

        class Registration:
            def GetServiceIdentifier(inner):
                return b'S' * 16

            def GetActionType(inner):
                return 'write'

            def GetWeight(inner):
                return Weight_TimeSensitive

        class Service:
            def GetWeight(inner):
                return Weight_TimeSensitive

            def Invoke(inner, request):
                self.assertEqual(current_weight(), Weight_TimeSensitive)
                return 'response', None

        class Selection:
            def GetServiceRegistration(inner):
                return Registration()

            def GetService(inner):
                return Service()

        def schedule(weight, operation):
            seen.append(weight)
            return operation()

        with use_scheduler(schedule):
            answer, error = self.dispatch.invoke_admitted_registration(
                Selection(), self.request, self.identity,
                admission_request=lambda *values: values, admission_service=self.gate)
        self.assertEqual((answer, error), ('response', None))
        self.assertEqual(seen, [Weight_Normal, Weight_TimeSensitive])

    def test_denial_and_admission_error_do_not_invoke_the_selected_service(self) -> None:
        class Denied:
            def IsAdmitted(inner_self):
                return False

        self.gate.response = Denied()
        answer, error = self.dispatch.invoke_admitted_registration(
            self.selected, self.request, self.identity,
            admission_request=lambda *values: values, admission_service=self.gate)
        self.assertIsNone(answer)
        self.assertIsInstance(error, self.dispatch.Refused)
        self.assertEqual(self.invocations, [])

        failure = RuntimeError('Rule unavailable')
        self.gate.response, self.gate.error = None, failure
        answer, error = self.dispatch.invoke_admitted_registration(
            self.selected, self.request, self.identity,
            admission_request=lambda *values: values, admission_service=self.gate)
        self.assertIsNone(answer)
        self.assertIs(error, failure)
        self.assertEqual(self.invocations, [])

    def test_missing_identity_or_selection_fails_closed_before_admission(self) -> None:
        for selected, identity in ((self.selected, None), (None, self.identity)):
            with self.subTest(selected=selected, identity=identity), self.assertRaises(self.dispatch.Refused):
                self.dispatch.invoke_admitted_registration(
                    selected, self.request, identity,
                    admission_request=lambda *values: values, admission_service=self.gate)
        self.assertEqual(self.gate_requests, [])
        self.assertEqual(self.invocations, [])

    def test_selected_service_without_do_fails_before_admission(self) -> None:
        class NoDoSelection:
            def GetServiceRegistration(inner_self):
                return self.selected.GetServiceRegistration()

            def GetService(inner_self):
                return object()

        with self.assertRaises(self.dispatch.Refused):
            self.dispatch.invoke_admitted_registration(
                NoDoSelection(), self.request, self.identity,
                admission_request=lambda *values: values, admission_service=self.gate)
        self.assertEqual(self.gate_requests, [])
        self.assertEqual(self.invocations, [])


if __name__ == '__main__':
    unittest.main()
