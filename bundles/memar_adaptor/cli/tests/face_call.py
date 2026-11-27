#!/usr/bin/env python3
# For license and copyright information please see the LEGAL file in the code repository

from __future__ import annotations

import importlib.machinery
import importlib.util
import os
import sys
import tempfile
import threading
import unittest
from pathlib import Path

BUDGET_SECONDS = 60
TESTS = Path(__file__).resolve().parent
FACE = TESTS.parent
TOP = FACE.parent.parent.parent
SERVER = TOP / 'bundles' / 'memar'
for folder in (TOP, FACE, SERVER, SERVER / 'services'):
    if str(folder) not in sys.path:
        sys.path.insert(0, str(folder))


def load_face():
    return importlib.import_module('bundles.memar_adaptor.cli.router')


class FaceBuildsServerCallWithoutHandingArgv(unittest.TestCase):

    def test_parsed_verb_becomes_fields_and_runs(self) -> None:
        face = load_face()
        top, _ = face.assemble(face.services())
        parsed = top.parse_args(['memar_update', '--quiet'])
        call = face.server_call(parsed)
        self.assertNotIn('argv', call)
        self.assertIn('fields', call)
        self.assertTrue(call['runs'])
        from bundles.memar.services.dispatch import dispatch
        answer = dispatch.handle(call)
        self.assertEqual(answer['status'], 0)
        pass  # memar_update --quiet may print nothing


class CliHandlerKeepsOverlappingInvocationContext(unittest.TestCase):

    def test_command_output_is_returned_from_the_request_context(self) -> None:
        from bundles.memar_adaptor.cli import handler

        answer = handler.answer({'argv': ['memar_update', '--quiet'], 'cwd': os.getcwd(), 'env': dict(os.environ), 'stdin': ''})
        self.assertEqual(answer['status'], 0)

    def test_argparse_help_and_errors_are_captured_in_the_request_context(self) -> None:
        from bundles.memar_adaptor.cli import handler

        context = {'cwd': os.getcwd(), 'env': dict(os.environ), 'stdin': ''}
        help_answer = handler.answer({'argv': ['--help'], **context})
        bad_answer = handler.answer({'argv': ['unknown_call'], **context})
        self.assertEqual(help_answer['status'], 0)
        self.assertIn('Memar', help_answer['stdout'])
        self.assertNotIn('Memar', help_answer['stderr'])
        self.assertEqual(bad_answer['status'], 2)
        self.assertIn('invalid choice', bad_answer['stderr'])

    def test_before_hooks_write_to_the_invocation_error_stream(self) -> None:
        from unittest.mock import patch
        from bundles.memar_adaptor.cli import handler
        from bundles.memar_adaptor.cli import router

        top = router.InvocationArgumentParser(prog='memar')
        top.add_argument('noop')
        call = {'argv': ['noop'], 'cwd': os.getcwd(), 'env': dict(os.environ), 'stdin': ''}
        def notice(argv, *, context):
            context.stderr.write('request notice\n')

        with patch.object(router, 'assembled', return_value=(top, [notice])):
            answer = handler.answer(call)
        self.assertEqual(answer['stderr'], 'request notice\n')

    def test_handler_answers_overlapping_calls_without_changing_process_state(self) -> None:
        from unittest.mock import patch
        from bundles.memar_adaptor.cli import handler
        from bundles.memar_adaptor.cli import router

        barrier = threading.Barrier(2)
        answers = {}
        failures = []
        folder = os.getcwd()
        environment = dict(os.environ)
        streams = (sys.stdin, sys.stdout, sys.stderr)

        def apply(parsed, *, context=None):
            barrier.wait(timeout=5)
            context.stdout.write(f"{parsed.label}|{context.cwd}|{context.env['PROBE']}|{context.stdin.read()}")
            return 0

        with tempfile.TemporaryDirectory() as first, tempfile.TemporaryDirectory() as second:
            folders = {'one': first, 'two': second}
            calls = {
                label: {'argv': [label], 'cwd': folders[label], 'env': {'PROBE': label}, 'stdin': f'input-{label}'}
                for label in ('one', 'two')
            }

            def parsed(argv, *, context=None):
                return type('Args', (), {'label': argv[0]})()

            def invoke(label):
                try:
                    answers[label] = handler.answer(calls[label])
                except BaseException as failure:
                    failures.append(failure)

            with patch.object(router, 'parsed_of', side_effect=parsed), patch.object(router, 'apply', side_effect=apply):
                threads = [threading.Thread(target=invoke, args=(label,)) for label in calls]
                for thread in threads:
                    thread.start()
                for thread in threads:
                    thread.join(timeout=10)

        self.assertFalse(any(thread.is_alive() for thread in threads), 'CLI requests did not finish')
        self.assertEqual(failures, [])
        self.assertEqual(os.getcwd(), folder)
        self.assertEqual(dict(os.environ), environment)
        self.assertEqual((sys.stdin, sys.stdout, sys.stderr), streams)
        self.assertEqual({label: answer['stdout'] for label, answer in answers.items()}, {
            'one': f'one|{calls["one"]["cwd"]}|one|input-one',
            'two': f'two|{calls["two"]["cwd"]}|two|input-two',
        })


if __name__ == '__main__':
    unittest.main()
