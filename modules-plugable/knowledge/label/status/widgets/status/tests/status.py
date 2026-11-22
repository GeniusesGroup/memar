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

BUDGET_SECONDS = 30

from modules.knowledge.label.primitive.label import Labels
Memory = import_module('modules.knowledge.label.tests.memory_labels').Memory
labels = 'modules-plugable.knowledge.label.status.labels'
Label_Active = import_module(f'{labels}.Active').Label_Active
Label_Queued = import_module(f'{labels}.Queued').Label_Queued
Label_Complete = import_module(f'{labels}.Complete').Label_Complete
status = import_module('modules-plugable.knowledge.label.status.widgets.status.status').status
POOL = (Label_Queued, Label_Active, Label_Complete)


class StatusWidget(unittest.TestCase):

    def test_a_word_sets_and_the_line_says_what_it_was(self) -> None:
        store = Memory(T=Labels((Label_Active.as_label,)))
        self.assertEqual(status(store, 'T', POOL, 'Complete'), 'T  status complete, was active')
        self.assertEqual(store.get('T'), Labels((Label_Complete.as_label,)))

    def test_a_thing_with_no_status_was_none(self) -> None:
        self.assertEqual(status(Memory(), 'T', POOL, 'queued'), 'T  status queued, was (none)')

    def test_no_word_reads_and_lists_the_allowed_words_and_writes_nothing(self) -> None:
        store = Memory(T=Labels((Label_Active.as_label,)))
        line = status(store, 'T', POOL)
        self.assertTrue(line.startswith('T  status active, was active'))
        for title in ('Queued', 'Active', 'Complete'):
            self.assertIn(title, line)
        self.assertEqual(store.puts, 0)

    def test_no_word_and_none_held_says_none(self) -> None:
        self.assertTrue(status(Memory(), 'T', POOL).startswith('T  status (none), was (none)'))

    def test_a_word_outside_the_pool_is_refused_and_nothing_is_written(self) -> None:
        store = Memory(T=Labels((Label_Active.as_label,)))
        with self.assertRaises(SystemExit):
            status(store, 'T', POOL, 'done')
        self.assertEqual(store.puts, 0)

    def test_only_from_refuses_through_the_widget_and_nothing_is_written(self) -> None:
        store = Memory(T=Labels((Label_Complete.as_label,)))
        with self.assertRaises(SystemExit):
            status(store, 'T', POOL, 'active', ('queued',))
        self.assertEqual(store.puts, 0)

    def test_nothing_is_kept_between_calls(self) -> None:
        store = Memory()
        status(store, 'T', POOL, 'queued')
        self.assertEqual(status(store, 'U', POOL, 'active'), 'U  status active, was (none)')


if __name__ == '__main__':
    unittest.main()
