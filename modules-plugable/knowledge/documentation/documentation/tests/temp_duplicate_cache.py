#!/usr/bin/env python3
# For license and copyright information please see the LEGAL file in the code repository
from __future__ import annotations
TIER = 'system'
BUDGET_SECONDS = 30
SUBPROCESS_COUNT = 0
WRITES_FILES = True
WAITS_ON_CLOCK = False
from importlib import import_module
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock
HERE = Path(__file__).resolve()
TOP = next(parent for parent in HERE.parents if (parent / 'bundles').is_dir())
sys.path.insert(0, str(TOP / 'bundles' / 'memar' / 'services'))
sys.path.insert(0, str(TOP))
sys.dont_write_bytecode = True
suite_scratch = import_module('modules.process.test.services.test_scratch').suite_scratch
checker = import_module('modules-plugable.knowledge.documentation.documentation.services.temp_duplicate')

class TemporaryContentRead(unittest.TestCase):

    def test_one_temp_content_check_reads_its_source_bytes_once(self) -> None:
        with tempfile.TemporaryDirectory(dir=suite_scratch(), prefix='tmp-duplicate-check-') as folder:
            path = Path(folder) / 'task' / 'temp' / 'draft.md'
            path.parent.mkdir(parents=True)
            path.write_bytes(b'scratch body\n')
            original = Path.read_bytes
            reads = []
            def counted(file):
                reads.append(file)
                return original(file)
            with mock.patch.object(checker._m_timeline_files, 'numbers', return_value=[]), mock.patch.object(Path, 'read_bytes', counted):
                problems = checker.temp_duplicate_problems(path)
            self.assertEqual(problems, [])
            self.assertEqual(reads, [path])

if __name__ == '__main__':
    unittest.main(verbosity=2)
