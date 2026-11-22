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
sys.path.insert(0, str(TOP))
sys.dont_write_bytecode = True
BUDGET_SECONDS = 30
DeclaredLabel = import_module('modules.knowledge.label.primitive.declared_label').DeclaredLabel

class ImportPath(unittest.TestCase):
    def test_label_file_imports_a_package_the_release_did_not_bundle(self):
        """A release holds a `modules` package without the folder a label file imports from; loading the file by path still works."""
        with tempfile.TemporaryDirectory() as made:
            root = Path(made) / 'modules' / 'sketchpad' / 'labels'
            root.mkdir(parents=True)
            (root / 'Base.py').write_text(
                'from modules.knowledge.label.primitive.declared_label import DeclaredLabel\n'
                'class Label_SketchBase(DeclaredLabel):\n    title = "SketchBase"\n    id = "01a14a04-6528-7a31-8d0e-5b7c1e2f9a41"\n', encoding='utf-8')
            (root / 'Top.py').write_text(
                'from modules.knowledge.label.primitive.declared_label import DeclaredLabel\n'
                'from modules.sketchpad.labels.Base import Label_SketchBase\n'
                'class Label_SketchTop(DeclaredLabel):\n    title = "SketchTop"\n    id = "01a14a04-6528-7a31-8d0e-5b7c1e2f9a42"\n', encoding='utf-8')
            held = import_module('modules')
            before = list(held.__path__)
            try:
                found = DeclaredLabel.import_path(root / 'Top.py')
                self.assertEqual(found.title, 'SketchTop')
            finally:
                held.__path__[:] = before if isinstance(held.__path__, list) else held.__path__
                for name in [n for n in sys.modules if n.startswith('modules.sketchpad')]:
                    del sys.modules[name]

    def test_a_package_the_release_bundled_as_a_package_of_its_own_still_finds_the_checkout_below_it(self):
        """A bundled package (`modules.sketchtwo`) holds only its frozen folder; the checkout's subpackage below it is reached too."""
        import types
        lines = ['from modules.knowledge.label.primitive.declared_label import DeclaredLabel']
        with tempfile.TemporaryDirectory() as made:
            root = Path(made) / 'modules' / 'sketchtwo' / 'inner' / 'labels'
            root.mkdir(parents=True)
            one = [*lines, 'class Label_SketchOne(DeclaredLabel):', '    title = "SketchOne"', '    id = "01a14a04-6528-7a31-8d0e-5b7c1e2f9a43"', '']
            two = [*lines, 'from modules.sketchtwo.inner.labels.One import Label_SketchOne', 'class Label_SketchTwo(DeclaredLabel):', '    title = "SketchTwo"', '    id = "01a14a04-6528-7a31-8d0e-5b7c1e2f9a44"', '']
            (root / 'One.py').write_text(chr(10).join(one), encoding='utf-8')
            (root / 'Two.py').write_text(chr(10).join(two), encoding='utf-8')
            bundled = types.ModuleType('modules.sketchtwo')
            bundled.__path__ = []
            sys.modules['modules.sketchtwo'] = bundled
            held = import_module('modules')
            before = list(held.__path__)
            try:
                found = DeclaredLabel.import_path(root / 'Two.py')
                self.assertEqual(found.title, 'SketchTwo')
            finally:
                held.__path__[:] = before
                for name in [n for n in sys.modules if n.startswith('modules.sketchtwo')]:
                    del sys.modules[name]

if __name__ == '__main__':
    unittest.main()
