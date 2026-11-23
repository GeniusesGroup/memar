#!/usr/bin/env python3
# For license and copyright information please see the LEGAL file in the code repository

from __future__ import annotations
from importlib import import_module
import contextlib
import io
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

TESTS = Path(__file__).resolve().parent
ROOT = next(path for path in TESTS.parents if path.name == 'bundles').parent
sys.path.insert(0, str(ROOT / 'bundles' / 'memar' / 'services'))
sys.path.insert(0, str(ROOT))
sys.dont_write_bytecode = True
TIER = 'system'
BUDGET_SECONDS = 20
WRITES_FILES = True
WAITS_ON_CLOCK = False

_m_test_scratch = import_module('modules.process.test.services.test_scratch')
suite_scratch = _m_test_scratch.suite_scratch
timeline_files = import_module('modules.management.timeline.services.timeline_files')
show_records = import_module('bundles.memar_adaptor.git.services.show_task_records')


class LocalTaskRecordContentCache(unittest.TestCase):

    def test_repeated_show_reads_local_timeline_content_once(self) -> None:
        with tempfile.TemporaryDirectory(dir=suite_scratch()) as scratch:
            root = Path(scratch)
            folder = root / 'task'
            folder.mkdir()
            with patch.object(timeline_files, '_tree', return_value=None):
                timeline_files.add_text(folder, 'plan', '# Plan\n\n## Request\nCache it.\n', 'agent')
            original = Path.read_bytes
            reads = []

            def count_bytes(path: Path) -> bytes:
                reads.append(path)
                return original(path)

            with patch.object(show_records, 'folder_of', return_value=folder):
                with patch.object(show_records.task_branch, 'held', return_value={}):
                    with patch.object(show_records.task_branch, 'read_blobs', return_value={}):
                        with patch.object(Path, 'read_bytes', count_bytes):
                            with contextlib.redirect_stdout(io.StringIO()):
                                show_records.show('20261123-T120000Z-1', root, ['plan'])
                                show_records.show('20261123-T120000Z-1', root, ['plan'])

            self.assertEqual(reads, [folder / timeline_files.content_name(1)])


if __name__ == '__main__':
    unittest.main(verbosity=2)
