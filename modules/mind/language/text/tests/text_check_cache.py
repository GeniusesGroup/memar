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
file_problems = import_module('modules.mind.language.text.services.text-check.text_check').file_problems

class TextCheckRead(unittest.TestCase):

    def test_repeated_checks_reuse_cached_raw_bytes_and_keep_the_same_result(self) -> None:
        with tempfile.TemporaryDirectory(dir=suite_scratch(), prefix='tmp-text-check-') as folder:
            path = Path(folder) / 'body.md'
            path.write_bytes(b'body\n')
            original = Path.read_bytes
            reads = []
            def counted(file):
                reads.append(file)
                return original(file)
            with mock.patch.object(Path, 'read_bytes', counted):
                first = file_problems(path)
                second = file_problems(path)
            self.assertEqual(first, second)
            self.assertEqual(reads, [path])

if __name__ == '__main__':
    unittest.main(verbosity=2)
