#!/usr/bin/env python3
# For license and copyright information please see the LEGAL file in the code repository

from __future__ import annotations
from importlib import import_module
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

TESTS = Path(__file__).resolve().parent
ROOT = next(path for path in TESTS.parents if path.name == 'modules-plugable').parent
sys.path.insert(0, str(ROOT / 'bundles' / 'memar' / 'services'))
sys.path.insert(0, str(ROOT))
sys.dont_write_bytecode = True
TIER = 'system'
BUDGET_SECONDS = 20
WRITES_FILES = True
WAITS_ON_CLOCK = False

_m_test_scratch = import_module('modules.process.test.services.test_scratch')
suite_scratch = _m_test_scratch.suite_scratch
plan_text = import_module('modules-plugable.knowledge.documentation.plan.services.plan_text')


class PlanTextContentCache(unittest.TestCase):

    def test_repeated_plan_reads_reuse_bytes_and_see_replacements(self) -> None:
        with tempfile.TemporaryDirectory(dir=suite_scratch()) as scratch:
            root = Path(scratch)
            path = root / 'task' / 'plan.md'
            path.parent.mkdir()
            path.write_text('---\nTitle: Task\nStatus: Active\n---\n# Task\n', encoding='utf-8', newline='\n')
            original_text = Path.read_text
            original_bytes = Path.read_bytes
            reads = {'text': 0, 'bytes': 0}

            def count_text(file: Path, *args, **kwargs):
                reads['text'] += 1
                return original_text(file, *args, **kwargs)

            def count_bytes(file: Path, *args, **kwargs):
                reads['bytes'] += 1
                return original_bytes(file, *args, **kwargs)

            with patch.object(Path, 'read_text', count_text), patch.object(Path, 'read_bytes', count_bytes):
                self.assertEqual(plan_text.read_plan(path).status, 'active')
                self.assertEqual(plan_text.read_plan(path).status, 'active')

            self.assertEqual(reads['text'] + reads['bytes'], 1)
            path.write_text('---\nTitle: Task\nStatus: Queued\n---\n# Task\n', encoding='utf-8', newline='\n')
            self.assertEqual(plan_text.read_plan(path).status, 'queued')


if __name__ == '__main__':
    unittest.main(verbosity=2)
