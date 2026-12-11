#!/usr/bin/env python3
# For license and copyright information please see the LEGAL file in the code repository

"""Unit tests for the Task claims Widget command adapter."""
from __future__ import annotations
from importlib import import_module
import argparse
import contextlib
import io
import sys
import unittest
from pathlib import Path

TESTS = Path(__file__).resolve().parent
ROOT = next(p for p in TESTS.parents if (p / 'modules-plugable').is_dir() and (p / 'bundles').is_dir())
for folder in (ROOT / 'bundles' / 'memar', ROOT):
    if str(folder) not in sys.path:
        sys.path.insert(0, str(folder))
sys.dont_write_bytecode = True

claims_widget = import_module('modules-plugable.management.task.widgets.claims.claims')

BUDGET_SECONDS = 10


class CommandAdapter(unittest.TestCase):

    def test_default_batch_calls_first_topic_operation_and_prints_its_transcript(self) -> None:
        class Widget:
            def __init__(self) -> None:
                self.call = None

            def Claim_First_Batch(self, count, project, fill):
                self.call = ('first', count, project, fill)
                return (['task-id'], 'claimed task-id\\n')

            def Claim_Topic_Batch(self, count, project, topic_text, fill):
                self.call = ('topic', count, project, topic_text, fill)
                return ([], '')

        widget = Widget()
        parser = argparse.ArgumentParser()
        command = claims_widget.describe(parser.add_subparsers(), widget=widget)
        args = parser.parse_args(['claims', '3', '--project-path', str(ROOT), '--fill'])
        output = io.StringIO()
        with contextlib.redirect_stdout(output):
            command(args)

        self.assertEqual(widget.call, ('first', 3, str(ROOT), True))
        self.assertEqual(output.getvalue(), 'claimed task-id\\n')

    def test_explicit_topic_is_parsed_before_widget_operation(self) -> None:
        class Widget:
            call = None

            def Claim_First_Batch(self, count, project, fill):
                raise AssertionError('explicit Topic must use Claim_Topic_Batch')

            def Claim_Topic_Batch(self, count, project, topic_text, fill):
                self.call = ('topic', count, project, topic_text, fill)
                return ([], 'empty\\n')

        widget = Widget()
        parser = argparse.ArgumentParser()
        command = claims_widget.describe(parser.add_subparsers(), widget=widget)
        args = parser.parse_args(['claims', '2', '--project', 'memar', '--label', 'Topic=docs'])
        output = io.StringIO()
        with contextlib.redirect_stdout(output):
            command(args)

        self.assertEqual(widget.call, ('topic', 2, 'memar', 'docs', False))
        self.assertEqual(output.getvalue(), 'empty\\n')


if __name__ == '__main__':
    unittest.main()
