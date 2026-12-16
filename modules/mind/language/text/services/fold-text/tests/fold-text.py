#!/usr/bin/env python3
# For license and copyright information please see the LEGAL file in the code repository
from __future__ import annotations
import importlib.util
import sys
import unittest
from pathlib import Path
BUDGET_SECONDS = 10
TESTS = Path(__file__).resolve().parent
TOP = next(p for p in TESTS.parents if (p / 'modules-plugable').is_dir() and (p / 'bundles').is_dir())
sys.dont_write_bytecode = True

def _load():
    path = TOP / 'modules' / 'mind' / 'language' / 'text' / 'services' / 'fold-text' / 'fold-text.py'
    spec = importlib.util.spec_from_file_location('text_fold_text', path)
    mod = importlib.util.module_from_spec(spec)
    assert spec.loader is not None
    spec.loader.exec_module(mod)
    return mod

class Text_Fold(unittest.TestCase):
    """Process: Text_Fold — fold characters so words compare (likeness.md Words of every script)."""

    @classmethod
    def setUpClass(cls) -> None:
        cls.mod = _load()

    def test_ascii_case_folds(self) -> None:
        self.assertEqual(self.mod.fold('AbC'), 'abc')

    def test_persian_digits_become_latin(self) -> None:
        self.assertEqual(self.mod.fold('۱۲۳'), '123')

    def test_arabic_yeh_and_kaf_become_persian(self) -> None:
        self.assertEqual(self.mod.fold('يك'), 'یک')

    def test_zwnj_is_a_separator(self) -> None:
        self.assertEqual(self.mod.fold('می‌روم'), 'می روم')

    def test_tatweel_and_diacritics_drop(self) -> None:
        self.assertEqual(self.mod.fold('كِـتَاب'), 'کتاب')

if __name__ == '__main__':
    unittest.main(verbosity=2)
