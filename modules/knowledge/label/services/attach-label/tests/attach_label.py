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
attach = import_module('modules.knowledge.label.services.attach-label.attach_label').attach
Memory = import_module('modules.knowledge.label.tests.memory_labels').Memory
RED = Label('red', new_id())
GREEN = Label('green', new_id())
BLUE = Label('blue', new_id())

class Attach(unittest.TestCase):

    def test_the_label_is_carried_after_every_label_the_thing_carried(self) -> None:
        store = Memory(a=Labels((RED, GREEN)))
        attach(store, 'a', BLUE)
        self.assertEqual(store.held['a'].items, (RED, GREEN, BLUE))

    def test_a_thing_that_carried_nothing_is_given_the_label(self) -> None:
        store = Memory()
        attach(store, 'a', RED)
        self.assertEqual(store.held['a'].items, (RED,))

    def test_a_label_already_carried_is_not_carried_twice_and_nothing_is_written(self) -> None:
        store = Memory(a=Labels((RED, GREEN)))
        attach(store, 'a', RED)
        self.assertEqual(store.held['a'].items, (RED, GREEN))
        self.assertEqual(store.puts, 0)

    def test_other_things_are_kept(self) -> None:
        store = Memory(a=Labels((RED,)), b=Labels((GREEN,)))
        attach(store, 'a', BLUE)
        self.assertEqual(store.held['b'].items, (GREEN,))

    def test_a_change_between_the_read_and_the_write_is_read_again_not_lost(self) -> None:
        store = Memory(a=Labels((RED,)))
        store.interfere['a'] = Labels((RED, GREEN))
        attach(store, 'a', BLUE)
        self.assertEqual(store.held['a'].items, (RED, GREEN, BLUE))

if __name__ == '__main__':
    unittest.main(verbosity=2)
