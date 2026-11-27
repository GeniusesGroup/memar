#!/usr/bin/env python3
# For license and copyright information please see the LEGAL file in the code repository
from __future__ import annotations
TIER = 'unit'
BUDGET_SECONDS = 15
import argparse
import io
import sys
from pathlib import Path
TOP = next(parent for parent in Path(__file__).resolve().parents if (parent / 'modules-plugable').is_dir())
sys.path[:0] = [str(TOP / 'bundles' / 'memar' / 'services'), str(TOP / 'bundles' / 'memar'), str(TOP)]
from importlib import import_module
import unittest
import unittest.mock

status = import_module('bundles.memar.services.resident.services.status')
stop = import_module('bundles.memar.services.resident.services.stop')

class RequestStreams(unittest.TestCase):

    def test_missing_server_message_uses_request_error_stream_and_root(self) -> None:
        context = type('Context', (), {'cwd': 'request/project', 'env': {'MEMAR_REPO': 'request/root'},
                                      'stdout': io.StringIO(), 'stderr': io.StringIO()})()
        args = argparse.Namespace(context=context)
        with unittest.mock.patch.object(status._m_memar_location, 'memar_repository', return_value=Path('request/root')) as locate, \
                unittest.mock.patch.object(status, 'ask', return_value=None) as ask:
            result = status.run(args)
        self.assertEqual(result, 1)
        locate.assert_called_once_with(context.cwd, environ=context.env)
        ask.assert_called_once()
        self.assertEqual(context.stdout.getvalue(), '')
        self.assertIn('no resident process is running', context.stderr.getvalue())

    def test_stop_message_uses_request_stdout_and_root(self) -> None:
        context = type('Context', (), {'cwd': 'request/project', 'env': {'MEMAR_REPO': 'request/root'},
                                      'stdout': io.StringIO(), 'stderr': io.StringIO()})()
        with unittest.mock.patch.object(stop._m_memar_location, 'memar_repository', return_value=Path('request/root')) as locate, \
                unittest.mock.patch.object(stop, 'ask', return_value={'stopped': True}):
            result = stop.run(argparse.Namespace(context=context))
        self.assertEqual(result, 0)
        locate.assert_called_once_with(context.cwd, environ=context.env)
        self.assertIn('asked to end', context.stdout.getvalue())
        self.assertEqual(context.stderr.getvalue(), '')

if __name__ == '__main__':
    unittest.main(verbosity=2)
