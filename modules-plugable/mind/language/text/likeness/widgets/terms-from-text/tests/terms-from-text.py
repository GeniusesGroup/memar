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
    """Process: Terms_From_Text — Fold, Lex_Source, Term_Intern."""

    @classmethod
    def setUpClass(cls) -> None:
        ir = _load(TOP / 'modules-plugable' / 'knowledge' / 'text' / 'lexical-models' / 'ir-words' / 'ir-words.py', 'ir_for_terms')
        intern = _load(TOP / 'modules-plugable' / 'knowledge' / 'text' / 'likeness' / 'services' / 'intern-term' / 'intern-term.py', 'intern_for_terms')
        widget = _load(TOP / 'modules-plugable' / 'knowledge' / 'text' / 'likeness' / 'widgets' / 'terms-from-text' / 'terms-from-text.py', 'terms_from_text_widget')
        cls.NoTerms = widget.NoTerms
        cls.widget = widget.TermsFromText(ir.IRWordsModel(), intern.Intern())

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

if __name__ == '__main__':
    unittest.main(verbosity=2)
