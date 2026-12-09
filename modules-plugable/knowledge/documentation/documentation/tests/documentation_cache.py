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
file_problems = import_module('modules.knowledge.text.services.text-check.text_check').file_problems
owed_hints = import_module('modules-plugable.knowledge.documentation.documentation.services.owed').owed_hints
content_check = import_module('modules-plugable.knowledge.documentation.documentation.services.content_check')

class DocumentationRead(unittest.TestCase):

    def test_byte_validation_and_owed_scan_share_cached_content(self) -> None:
        with tempfile.TemporaryDirectory(dir=suite_scratch(), prefix='tmp-documentation-cache-') as folder:
            root = Path(folder)
            path = root / 'document.md'
            path.write_bytes(b'# Document\n\nText.\n')
            original_bytes = Path.read_bytes
            original_text = Path.read_text
            byte_reads = []
            text_reads = []
            def counted_bytes(file):
                byte_reads.append(file)
                return original_bytes(file)
            def counted_text(file, *args, **kwargs):
                text_reads.append(file)
                return original_text(file, *args, **kwargs)
            with mock.patch.object(Path, 'read_bytes', counted_bytes), mock.patch.object(Path, 'read_text', counted_text):
                file_problems(path)
                content_check.document_hints(path, {}, root)
                hints = owed_hints([path], root)
            self.assertEqual(hints, [])
            self.assertEqual(byte_reads, [path])
            self.assertEqual(text_reads, [])

if __name__ == '__main__':
    unittest.main(verbosity=2)
