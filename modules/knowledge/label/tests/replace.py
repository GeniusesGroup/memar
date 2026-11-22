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
from modules.knowledge.label.primitive.declared_label import DeclaredLabel
from modules.knowledge.label.primitive.label import Label, Labels, new_id
replace = import_module('modules.knowledge.label.services.replace-label.replace_label').replace
Memory = import_module('modules.knowledge.label.tests.memory_labels').Memory
class Label_First(DeclaredLabel):
    title = 'First'
    id = '01a14a04-6528-7a31-8d0e-5b7c1e2f9a40'

class Label_Second(DeclaredLabel):
    title = 'Second'
    id = '01a14a04-6528-7bfa-9f3c-2f2d6a6f4b10'
RED = Label('red', new_id())
GREEN = Label('green', new_id())
BLUE = Label('blue', new_id())
GOLD = Label('gold', new_id())

class Replace(unittest.TestCase):

    def test_the_new_label_stands_where_the_old_one_stood(self) -> None:
        store = Memory(a=Labels((RED, GREEN, BLUE)))
        replace(store, 'a', GREEN, GOLD)
        self.assertEqual(store.held['a'].items, (RED, GOLD, BLUE))

    def test_every_other_label_and_other_things_are_kept(self) -> None:
        store = Memory(a=Labels((RED, GREEN)), b=Labels((GREEN,)))
        replace(store, 'a', RED, BLUE)
        self.assertEqual(store.held['a'].items, (BLUE, GREEN))
        self.assertEqual(store.held['b'].items, (GREEN,))

    def test_a_thing_that_does_not_carry_the_old_label_is_refused(self) -> None:
        store = Memory(a=Labels((RED,)))
        with self.assertRaises(SystemExit) as refused:
            replace(store, 'a', GREEN, GOLD)
        self.assertIn('green', str(refused.exception))
        with self.assertRaises(SystemExit):
            replace(store, 'unknown', GREEN, GOLD)

    def test_a_refusal_leaves_the_store_untouched(self) -> None:
        store = Memory(a=Labels((RED, BLUE)))
        with self.assertRaises(SystemExit):
            replace(store, 'a', GREEN, GOLD)
        self.assertEqual(store.held, {'a': Labels((RED, BLUE))})
        self.assertEqual(store.puts, 0)

    def test_a_new_label_already_carried_is_not_carried_twice(self) -> None:
        store = Memory(a=Labels((RED, GREEN)))
        replace(store, 'a', RED, GREEN)
        self.assertEqual(store.held['a'].items, (GREEN,))

    def test_a_change_between_the_read_and_the_write_is_read_again_not_lost(self) -> None:
        store = Memory(a=Labels((RED, GREEN)))
        store.interfere['a'] = Labels((RED, GREEN, BLUE))
        replace(store, 'a', GREEN, GOLD)
        self.assertEqual(store.held['a'].items, (RED, GOLD, BLUE))

    def test_a_change_that_takes_the_old_label_away_is_refused(self) -> None:
        store = Memory(a=Labels((RED, GREEN)))
        store.interfere['a'] = Labels((RED,))
        with self.assertRaises(SystemExit):
            replace(store, 'a', GREEN, GOLD)
        self.assertEqual(store.held['a'].items, (RED,))

    def test_a_status_swap_works(self) -> None:
        store = Memory(task=Labels((RED, Label_First.as_label)))
        replace(store, 'task', Label_First.as_label, Label_Second.as_label)
        self.assertEqual(store.held['task'].items, (RED, Label_Second.as_label))

if __name__ == '__main__':
    unittest.main(verbosity=2)
