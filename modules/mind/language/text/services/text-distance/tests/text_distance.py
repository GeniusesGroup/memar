#!/usr/bin/env python3
# For license and copyright information please see the LEGAL file in the code repository
from __future__ import annotations
import sys
import unittest
from importlib import import_module
from pathlib import Path
BUDGET_SECONDS = 10
TESTS = Path(__file__).resolve().parent
TOP = next(p for p in TESTS.parents if (p / 'modules-plugable').is_dir() and (p / 'bundles').is_dir())
sys.path.insert(0, str(TOP / 'bundles' / 'memar' / 'services'))
sys.path.insert(1, str(TOP / 'bundles' / 'memar'))
sys.path.insert(2, str(TOP))
sys.dont_write_bytecode = True
distance = import_module('modules.mind.language.text.services.text-distance.text_distance').distance

class Distance(unittest.TestCase):

    def test_equal_texts_are_apart_by_nothing(self) -> None:
        self.assertEqual(distance('', ''), 0)
        self.assertEqual(distance('design', 'design'), 0)

    def test_one_edit_of_each_kind_counts_one(self) -> None:
        self.assertEqual(distance('design', 'designs'), 1)
        self.assertEqual(distance('designs', 'design'), 1)
        self.assertEqual(distance('design', 'desigh'), 1)

    def test_a_text_against_nothing_is_its_length(self) -> None:
        self.assertEqual(distance('', 'abc'), 3)
        self.assertEqual(distance('abc', ''), 3)

    def test_the_known_distances(self) -> None:
        for one, two, edits in (('kitten', 'sitting', 3), ('flaw', 'lawn', 2), ('implement', 'implemnt', 1), ('abc', 'xyz', 3)):
            with self.subTest(one=one, two=two):
                self.assertEqual(distance(one, two), edits)

    def test_the_distance_is_the_same_either_way(self) -> None:
        self.assertEqual(distance('critique', 'critic'), distance('critic', 'critique'))
if __name__ == '__main__':
    unittest.main(verbosity=2)
