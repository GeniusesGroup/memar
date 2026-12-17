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

class GitBinding(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        cls.template = tempfile.TemporaryDirectory()
        cls.project = Path(cls.template.name) / 'project'
        subprocess.run(['git', 'init', '-q', str(cls.project)], check=True, capture_output=True)

    @classmethod
    def tearDownClass(cls):
        cls.template.cleanup()

    def setUp(self):
        self.folder = tempfile.TemporaryDirectory()
        self.project = Path(self.folder.name) / 'project'
        shutil.copytree(type(self).project, self.project)
        self.adapters = []

    def tearDown(self):
        for adapter in self.adapters:
            adapter.close()
        self.folder.cleanup()

    def adapter(self, reference):
        adapter = git.Git_Memory_Binding(str(self.project), reference, data_area=str(Path(self.folder.name) / 'indexes'))
        self.adapters.append(adapter)
        return adapter

    def test_bindings_compare_repository_and_reference(self):
        first = self.adapter('refs/memar/records')
        same = self.adapter('refs/memar/records')
        other = self.adapter('refs/memar/other')
        self.assertTrue(first.same_binding(same))
        self.assertFalse(first.same_binding(other))

    def test_invalid_and_private_references_are_refused(self):
        for name in ('refs/memar-local/x', 'refs/a..b', 'refs/a/', 'refs/a.lock', 'heads/x'):
            with self.subTest(name=name), self.assertRaises(git.BadReference):
                self.adapter(name)

    def test_unknown_publish_mode_is_refused(self):
        with self.assertRaises(git.BadParameter):
            git.Git_Memory_Binding(str(self.project), 'refs/memar/records', publish='sometimes')

if __name__ == '__main__':
    unittest.main()
