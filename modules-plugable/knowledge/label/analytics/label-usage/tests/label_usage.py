#!/usr/bin/env python3
# For license and copyright information please see the LEGAL file in the code repository
from __future__ import annotations
import importlib.util
import sys
import unittest
from pathlib import Path
TESTS = Path(__file__).resolve().parent
TOP = next(p for p in TESTS.parents if (p / 'modules-plugable').is_dir() and (p / 'bundles').is_dir())
sys.path.insert(0, str(TOP / 'bundles' / 'memar' / 'services'))
sys.path.insert(1, str(TOP / 'bundles' / 'memar'))
sys.path.insert(2, str(TOP))
sys.dont_write_bytecode = True
BUDGET_SECONDS = 20
from modules.knowledge.label.primitive.label import new_id

def _load_usage():
    path = TOP / 'modules-plugable' / 'knowledge' / 'label' / 'analytics' / 'label-usage' / 'label_usage.py'
    spec = importlib.util.spec_from_file_location('label_usage', path)
    mod = importlib.util.module_from_spec(spec)
    assert spec.loader is not None
    spec.loader.exec_module(mod)
    return mod.usage
usage = _load_usage()
ONE = new_id()
TWO = new_id()

class LabelUsage(unittest.TestCase):

    def test_the_count_is_how_many_times_the_identifier_occurs(self) -> None:
        ids = [ONE, TWO, ONE, ONE]
        self.assertEqual(usage(ids, ONE), 3)
        self.assertEqual(usage(ids, TWO), 1)

    def test_an_identifier_that_does_not_occur_counts_nothing(self) -> None:
        self.assertEqual(usage([ONE], TWO), 0)
        self.assertEqual(usage([], ONE), 0)

    def test_the_identifiers_given_are_not_changed(self) -> None:
        ids = [ONE, TWO, ONE]
        usage(ids, ONE)
        self.assertEqual(ids, [ONE, TWO, ONE])

if __name__ == '__main__':
    unittest.main(verbosity=2)
