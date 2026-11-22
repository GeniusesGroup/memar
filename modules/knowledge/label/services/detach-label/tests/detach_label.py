#!/usr/bin/env python3
# For license and copyright information please see the LEGAL file in the code repository
from __future__ import annotations
import sys
import unittest
from importlib import import_module
from pathlib import Path
TESTS = Path(__file__).resolve().parent
TOP = next(p for p in TESTS.parents if (p / 'modules-plugable').is_dir() and (p / 'bundles').is_dir())
sys.path.insert(0, str(TOP / 'bundles' / 'memar' / 'services'))
sys.path.insert(1, str(TOP / 'bundles' / 'memar'))
sys.path.insert(2, str(TOP))
sys.dont_write_bytecode = True
BUDGET_SECONDS = 20
from modules.knowledge.label.primitive.label import Label, Labels, new_id
detach = import_module('modules.knowledge.label.services.detach-label.detach_label').detach
Memory = import_module('modules.knowledge.label.tests.memory_labels').Memory
RED = Label('red', new_id())
GREEN = Label('green', new_id())
BLUE = Label('blue', new_id())

class Detach(unittest.TestCase):

    def test_every_other_label_is_kept_in_its_place(self) -> None:
        store = Memory(a=Labels((RED, GREEN, BLUE)))
        detach(store, 'a', GREEN)
        self.assertEqual(store.held['a'].items, (RED, BLUE))

    def test_a_thing_that_does_not_carry_the_label_is_left_as_it_is_and_nothing_is_written(self) -> None:
        store = Memory(a=Labels((RED,)))
        detach(store, 'a', GREEN)
        detach(store, 'unknown', GREEN)
        self.assertEqual(store.held['a'].items, (RED,))
        self.assertEqual(store.puts, 0)

    def test_the_label_is_taken_by_its_identifier_not_its_title(self) -> None:
        store = Memory(a=Labels((RED, GREEN)))
        detach(store, 'a', Label('other title', GREEN.id))
        self.assertEqual(store.held['a'].items, (RED,))

    def test_a_change_between_the_read_and_the_write_is_read_again_not_lost(self) -> None:
        store = Memory(a=Labels((RED, GREEN)))
        store.interfere['a'] = Labels((RED, GREEN, BLUE))
        detach(store, 'a', GREEN)
        self.assertEqual(store.held['a'].items, (RED, BLUE))

if __name__ == '__main__':
    unittest.main(verbosity=2)
