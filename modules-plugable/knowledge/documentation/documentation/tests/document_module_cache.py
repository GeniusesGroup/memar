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
document_module = import_module('modules-plugable.knowledge.documentation.documentation.services.document_module')


class DocumentModuleContentCache(unittest.TestCase):

    def test_repeated_name_reads_reuse_khayyam_file_bytes(self) -> None:
        with tempfile.TemporaryDirectory(dir=suite_scratch()) as scratch:
            root = Path(scratch)
            module = root / 'modules' / 'sample'
            module.mkdir(parents=True)
            source = module / 'types.kh'
            source.write_text('tp Sample Sample {\n    name Text\n}\n', encoding='utf-8', newline='\n')
            original_text = Path.read_text
            original_bytes = Path.read_bytes
            reads = {'text': 0, 'bytes': 0}

            def count_text(path: Path, *args, **kwargs):
                reads['text'] += 1
                return original_text(path, *args, **kwargs)

            def count_bytes(path: Path, *args, **kwargs):
                reads['bytes'] += 1
                return original_bytes(path, *args, **kwargs)

            with patch.object(Path, 'read_text', count_text), patch.object(Path, 'read_bytes', count_bytes):
                first = document_module.declared_names(module, root, {})
                second = document_module.declared_names(module, root, {})

            self.assertIn('sample', first)
            self.assertEqual(second, first)
            self.assertEqual(reads['text'] + reads['bytes'], 1)


if __name__ == '__main__':
    unittest.main(verbosity=2)
