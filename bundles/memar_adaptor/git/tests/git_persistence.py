#!/usr/bin/env python3
# For license and copyright information please see the LEGAL file in the code repository
from __future__ import annotations
from importlib import import_module
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

TIER = 'system'
BUDGET_SECONDS = 120
ROOT = next(path for path in Path(__file__).resolve().parents if path.name == 'bundles').parent
sys.path.insert(0, str(ROOT))
sys.dont_write_bytecode = True
git = import_module('bundles.memar_adaptor.git.git')
objects = import_module('bundles.memar_adaptor.git.services._objects')

class GitPersistence(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        cls.template = tempfile.TemporaryDirectory()
        cls.project_template = Path(cls.template.name) / 'project'
        cls.project_template.mkdir()
        subprocess.run(['git', 'init', '-q', str(cls.project_template)], check=True, capture_output=True)

    @classmethod
    def tearDownClass(cls):
        cls.template.cleanup()

    def setUp(self):
        self.folder = tempfile.TemporaryDirectory()
        self.root = Path(self.folder.name)
        self.project = self.root / 'project'
        shutil.copytree(self.project_template, self.project)
        self.adapter = git.Git_Memory_Binding(str(self.project), 'refs/memar/test-records', data_area=str(self.root / 'indexes'))
        self.objects = objects.GitObjects(self.adapter)

    def tearDown(self):
        self.objects.close()
        self.folder.cleanup()

    def test_reference_swap_publishes_all_objects_together(self):
        sentinel = self.project / 'working.txt'
        sentinel.write_bytes(b'working tree')
        initial = self.objects.snapshot()
        self.assertEqual(initial.keys(), ())
        self.assertTrue(self.objects.commit(initial, [(b'one', b'first'), (b'two', b'second')]))
        published = self.objects.snapshot()
        self.assertEqual(published.keys(), (b'one', b'two'))
        self.assertEqual(published.get(published.keys()), (b'first', b'second'))
        self.assertEqual(initial.get([b'one', b'two']), (None, None))
        self.assertEqual(sentinel.read_bytes(), b'working tree')
        self.assertFalse((self.project / 'one').exists())

    def test_stale_reference_cannot_overwrite_a_newer_commit(self):
        first = self.objects.snapshot()
        self.assertTrue(self.objects.commit(first, [(b'one', b'first')]))
        second = self.objects.snapshot()
        self.assertTrue(self.objects.commit(second, [(b'two', b'second')]))
        self.assertFalse(self.objects.commit(second, [(b'three', b'third')]))
        current = self.objects.snapshot()
        self.assertEqual(current.keys(), (b'one', b'two'))
        self.assertEqual(second.get([b'one', b'two']), (b'first', None))

    def test_reopening_rebuilds_from_the_reference_without_derived_index(self):
        self.assertTrue(self.objects.commit(self.objects.snapshot(), [(b'one', b'first'), (b'two', b'second')]))
        revision = self.objects.snapshot().revision
        self.adapter._medium_of().drop_index()
        self.objects.close()
        self.objects = objects.GitObjects(self.adapter)
        reopened = self.objects.snapshot()
        self.assertEqual(reopened.revision, revision)
        self.assertEqual(reopened.get([b'one', b'two']), (b'first', b'second'))

    def test_shared_publication_acknowledges_the_committed_reference(self):
        self.objects.close()
        shared = self.root / 'shared.git'
        subprocess.run(['git', 'init', '-q', '--bare', str(shared)], check=True, capture_output=True)
        self.adapter = git.Git_Memory_Binding(str(self.project), 'refs/memar/test-records', data_area=str(self.root / 'indexes'), shared=str(shared), publish=git.Publish.NOW.value)
        self.objects = objects.GitObjects(self.adapter)
        self.assertTrue(self.objects.commit(self.objects.snapshot(), [(b'one', b'first')]))
        revision = self.objects.snapshot().revision
        medium = self.adapter._medium_of()
        self.assertEqual(medium.object_id(medium.published), revision)
        self.assertEqual(self.adapter.shared_state(), bytes.fromhex(revision))

if __name__ == '__main__':
    unittest.main()

