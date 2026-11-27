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
                         (folder, 'yes', 'request-1', 'session-a'))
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


if __name__ == '__main__':
    unittest.main()
