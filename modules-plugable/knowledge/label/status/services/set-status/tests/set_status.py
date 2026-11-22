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

from modules.knowledge.label.primitive.label import Label, Labels, new_id
Memory = import_module('modules.knowledge.label.tests.memory_labels').Memory
labels = 'modules-plugable.knowledge.label.status.labels'
Label_Active = import_module(f'{labels}.Active').Label_Active
Label_Queued = import_module(f'{labels}.Queued').Label_Queued
Label_Complete = import_module(f'{labels}.Complete').Label_Complete
Label_Paused = import_module(f'{labels}.Paused').Label_Paused
module = import_module('modules-plugable.knowledge.label.status.services.set-status.set_status')
set_status = module.set_status
POOL = (Label_Queued, Label_Active, Label_Complete)
ACTIVE = Label_Active.as_label
QUEUED = Label_Queued.as_label
COMPLETE = Label_Complete.as_label
PAUSED = Label_Paused.as_label
PLAIN = Label('plain', new_id())
MODULE_DIR = Path(module.__file__).resolve().parent.parent


class SetStatus(unittest.TestCase):

    def test_the_word_is_assigned_when_none_is_held(self) -> None:
        store = Memory()
        set_status(store, 'T', 'queued', POOL)
        self.assertEqual(store.get('T'), Labels((QUEUED,)))

    def test_the_held_word_of_the_pool_is_replaced_where_it_stood(self) -> None:
        store = Memory(T=Labels((PLAIN, ACTIVE)))
        set_status(store, 'T', 'complete', POOL)
        self.assertEqual(store.get('T'), Labels((PLAIN, COMPLETE)))

    def test_other_labels_are_kept_in_order(self) -> None:
        other = Label('other', new_id())
        store = Memory(T=Labels((other, ACTIVE, PLAIN)))
        set_status(store, 'T', 'queued', POOL)
        self.assertEqual(store.get('T'), Labels((other, QUEUED, PLAIN)))

    def test_a_status_word_outside_the_pool_is_kept(self) -> None:
        store = Memory(T=Labels((PAUSED, ACTIVE)))
        set_status(store, 'T', 'complete', POOL)
        self.assertEqual(store.get('T'), Labels((PAUSED, COMPLETE)))

    def test_the_word_is_normalized_by_strip_and_lower_case(self) -> None:
        store = Memory()
        set_status(store, 'T', '  COMPLETE ', POOL)
        self.assertEqual(store.get('T'), Labels((COMPLETE,)))

    def test_setting_the_held_word_writes_nothing(self) -> None:
        store = Memory(T=Labels((ACTIVE,)))
        set_status(store, 'T', 'active', POOL)
        self.assertEqual(store.puts, 0)

    def test_a_word_outside_the_pool_is_refused_naming_the_pool_and_nothing_is_written(self) -> None:
        store = Memory(T=Labels((ACTIVE,)))
        with self.assertRaises(SystemExit) as refused:
            set_status(store, 'T', 'paused', POOL)
        for title in ('Queued', 'Active', 'Complete'):
            self.assertIn(title, str(refused.exception.code))
        self.assertEqual(store.puts, 0)

    def test_an_only_from_word_outside_the_pool_is_refused(self) -> None:
        store = Memory(T=Labels((ACTIVE,)))
        with self.assertRaises(SystemExit):
            set_status(store, 'T', 'complete', POOL, only_from=('paused',))
        self.assertEqual(store.puts, 0)

    def test_only_from_refuses_when_the_held_status_is_not_among_them(self) -> None:
        store = Memory(T=Labels((COMPLETE,)))
        with self.assertRaises(SystemExit):
            set_status(store, 'T', 'active', POOL, only_from=('queued',))
        self.assertEqual(store.puts, 0)

    def test_only_from_refuses_when_none_is_held(self) -> None:
        store = Memory()
        with self.assertRaises(SystemExit):
            set_status(store, 'T', 'active', POOL, only_from=('queued',))
        self.assertEqual(store.puts, 0)

    def test_only_from_applies_when_the_held_status_is_among_them(self) -> None:
        store = Memory(T=Labels((QUEUED,)))
        set_status(store, 'T', 'active', POOL, only_from=('queued', 'active'))
        self.assertEqual(store.get('T'), Labels((ACTIVE,)))

    def test_a_change_that_stays_inside_only_from_applies(self) -> None:
        store = Memory(T=Labels((QUEUED,)))
        set_status(store, 'T', 'active', POOL, only_from=('queued', 'active'))
        set_status(store, 'T', 'queued', POOL, only_from=('queued', 'active'))
        self.assertEqual(store.get('T'), Labels((QUEUED,)))

    def test_a_change_made_between_the_read_and_the_write_is_checked_again(self) -> None:
        store = Memory(T=Labels((QUEUED,)))
        store.interfere['T'] = Labels((COMPLETE,))
        with self.assertRaises(SystemExit):
            set_status(store, 'T', 'active', POOL, only_from=('queued',))
        self.assertEqual(store.held['T'], Labels((COMPLETE,)))
        self.assertEqual(store.makes, 1)
        self.assertEqual(store.puts, 0)

    def test_the_module_imports_neither_task_nor_documentation(self) -> None:
        for path in MODULE_DIR.rglob('*.py'):
            if 'tests' in path.parts:
                continue
            text = path.read_text(encoding='utf8')
            self.assertNotIn('management', text, path.name)
            self.assertNotIn('documentation', text, path.name)

    def test_service_uuid_is_declared(self) -> None:
        self.assertEqual(module.SERVICE_SET, 'a8f521cf-d7dd-5c98-b24c-ca907a12da4b')
        self.assertEqual(module.SERVICE_UUID, module.SERVICE_SET)


class TextsNameTheService(unittest.TestCase):

    def test_the_task_document_names_the_call_that_sets_a_status(self) -> None:
        line = 'memar status_set ID WORD --project NAME'
        for name in ('modules/management/task/task.md',):
            self.assertIn(line, (TOP / name).read_text(encoding='utf-8'), name)

    def test_no_document_names_the_label_status_verb(self) -> None:
        for name in ('.agents/skills/memar/SKILL.md', 'modules/management/task/task.md', 'modules-plugable/management/task/task.md'):
            self.assertNotIn('memar label status', (TOP / name).read_text(encoding='utf-8'), name)

if __name__ == '__main__':
    unittest.main()
