#!/usr/bin/env python3
# For license and copyright information please see the LEGAL file in the code repository
from __future__ import annotations
import sys
import tempfile
import unittest
from importlib import import_module
from pathlib import Path
TESTS = Path(__file__).resolve().parent
TOP = next(p for p in TESTS.parents if (p / 'modules-plugable').is_dir() and (p / 'bundles').is_dir())
sys.path.insert(0, str(TOP / 'bundles' / 'memar' / 'services'))
sys.path.insert(1, str(TOP))
sys.dont_write_bytecode = True
BUDGET_SECONDS = 10
declared_label = import_module('modules.knowledge.label.primitive.declared_label')
DeclaredLabel = declared_label.DeclaredLabel

class EnsureUnder(unittest.TestCase):

    def setUp(self) -> None:
        self.dir = tempfile.TemporaryDirectory()
        self.package = f'ensure_under_probe_{abs(hash(self.dir.name))}'
        root = Path(self.dir.name) / self.package
        for part in ('labels', 'other'):
            (root / part).mkdir(parents=True)
            (root / part / 'Marker.py').write_text(f'LOADED = "{part}"\n', encoding='utf-8')
        sys.path.insert(0, self.dir.name)
        self.before = declared_label._DECLARED_MODULES
        declared_label._ENSURED_PACKAGES.discard(self.package)

    def tearDown(self) -> None:
        declared_label._DECLARED_MODULES = self.before
        sys.path.remove(self.dir.name)
        for name in [name for name in sys.modules if name.startswith(self.package)]:
            del sys.modules[name]
        self.dir.cleanup()

    def test_only_the_declared_label_modules_under_the_package_are_imported(self) -> None:
        DeclaredLabel.declare_modules((f'{self.package}.labels.Marker', f'{self.package}.other.Marker', 'unrelated.labels.Marker'))
        DeclaredLabel.ensure_under(self.package)
        self.assertIn(f'{self.package}.labels.Marker', sys.modules)
        self.assertNotIn(f'{self.package}.other.Marker', sys.modules)

    def test_no_folder_is_walked_when_nothing_is_declared(self) -> None:
        DeclaredLabel.declare_modules(())
        DeclaredLabel.ensure_under(self.package)
        self.assertNotIn(f'{self.package}.labels.Marker', sys.modules)

if __name__ == '__main__':
    unittest.main()
