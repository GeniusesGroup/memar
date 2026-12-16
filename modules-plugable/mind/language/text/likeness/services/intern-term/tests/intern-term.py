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
    path = TOP / 'modules-plugable' / 'mind' / 'language' / 'text' / 'likeness' / 'services' / 'intern-term' / 'intern-term.py'
    spec = importlib.util.spec_from_file_location('term_intern', path)
    mod = importlib.util.module_from_spec(spec)
    assert spec.loader is not None
    spec.loader.exec_module(mod)
    return mod

class Term_Intern(unittest.TestCase):
    """Process: Term_Intern — find or mint Term by surface in the IR lexicon."""

    @classmethod
    def setUpClass(cls) -> None:
        cls.mod = _load()

    def test_same_surface_same_id(self) -> None:
        intern = self.mod.Intern()
        one = intern.intern('ساختار')
        two = intern.intern('ساختار')
        self.assertEqual(one.id, two.id)
        self.assertEqual(one.surface, 'ساختار')

    def test_different_surfaces_differ(self) -> None:
        intern = self.mod.Intern()
        self.assertNotEqual(intern.intern('a').id, intern.intern('b').id)

    def test_empty_surface_refused(self) -> None:
        intern = self.mod.Intern()
        with self.assertRaises(self.mod.EmptySurface):
            intern.intern('')

if __name__ == '__main__':
    unittest.main(verbosity=2)
