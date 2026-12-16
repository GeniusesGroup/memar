#!/usr/bin/env python3
# For license and copyright information please see the LEGAL file in the code repository
from __future__ import annotations
import importlib.util
import math
import sys
import unittest
from pathlib import Path
BUDGET_SECONDS = 15
TESTS = Path(__file__).resolve().parent
TOP = next(p for p in TESTS.parents if (p / 'modules-plugable').is_dir() and (p / 'bundles').is_dir())
sys.dont_write_bytecode = True

def _load(path: Path, name: str):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    assert spec.loader is not None
    spec.loader.exec_module(mod)
    return mod

class Label:

    def __init__(self, title: str) -> None:
        self.title = title

class Counts:

    def __init__(self, text_count: int, frequency: dict[str, int]) -> None:
        self._text_count = text_count
        self._frequency = frequency

    def text_count(self, scope) -> int:
        return self._text_count

    def frequency(self, scope, label_title: str) -> int:
        return self._frequency.get(label_title, 0)

class Likeness_Sign(unittest.TestCase):
    """Process: Likeness_Sign — tf×rarity weights, top-K, unit length."""

    @classmethod
    def setUpClass(cls) -> None:
        cls.sign_fn = staticmethod(_load(TOP / 'modules-plugable' / 'mind' / 'language' / 'text' / 'likeness' / 'services' / 'sign-text' / 'sign-text.py', 'sign_wt').sign)

    def test_unit_length_and_rarity(self) -> None:
        labels = [Label('rare'), Label('common'), Label('common')]
        counts = Counts(9, {'common': 8, 'rare': 0})
        signature = type(self).sign_fn(labels, counts, 'scope', keep_limit=64)
        by_title = dict(signature)
        self.assertIn('rare', by_title)
        self.assertIn('common', by_title)
        self.assertGreater(by_title['rare'], by_title['common'])
        norm = math.sqrt(sum(w * w for w in by_title.values()))
        self.assertAlmostEqual(norm, 1.0, places=6)

    def test_keeps_at_most_k(self) -> None:
        labels = [Label(f'w{i}') for i in range(10)]
        signature = type(self).sign_fn(labels, None, None, keep_limit=3)
        self.assertEqual(len(signature), 3)

if __name__ == '__main__':
    unittest.main(verbosity=2)
