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

def _load(path: Path, name: str):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    assert spec.loader is not None
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod

class Terms_From_Text(unittest.TestCase):
    """Terms_From_Text folds text, selects retrieval candidates and interns them."""

    @classmethod
    def setUpClass(cls) -> None:
        intern = _load(TOP / 'modules-plugable' / 'mind' / 'language' / 'text' / 'likeness' / 'services' / 'intern-term' / 'intern-term.py', 'intern_for_terms')
        widget = _load(TOP / 'modules-plugable' / 'mind' / 'language' / 'text' / 'likeness' / 'widgets' / 'terms-from-text' / 'terms-from-text.py', 'terms_from_text_widget')
        cls.NoTerms = widget.NoTerms
        cls.widget = widget.TermsFromText(intern.Intern())

    def test_persian_and_latin_surfaces_become_terms(self) -> None:
        terms = self.widget.from_text('Hello ساختار')
        surfaces = [term.surface for term in terms]
        self.assertEqual(surfaces, ['hello', 'ساختار'])

    def test_zwnj_folds_before_lex(self) -> None:
        terms = self.widget.from_text('می‌روم')
        self.assertEqual([term.surface for term in terms], ['می', 'روم'])

    def test_empty_text_refused(self) -> None:
        with self.assertRaises(self.NoTerms):
            self.widget.from_text('   ')

    def test_duplicate_surfaces_once(self) -> None:
        terms = self.widget.from_text('one one')
        self.assertEqual([term.surface for term in terms], ['one'])

    def test_paired_script_surfaces_overlap(self) -> None:
        terms = self.widget.from_text('甲乙丙 甲乙')
        self.assertEqual([term.surface for term in terms], ['甲乙', '乙丙'])

    def test_mixed_script_runs(self) -> None:
        terms = self.widget.from_text('ab世界你 世界你ab')
        self.assertEqual([term.surface for term in terms], ['ab世界你', '世界', '界你', 'ab'])

    def test_length_policy(self) -> None:
        terms = self.widget.from_text('a ' + 'b' * 40 + ' ' + 'c' * 41)
        self.assertEqual([term.surface for term in terms], ['b' * 40])

if __name__ == '__main__':
    unittest.main(verbosity=2)
