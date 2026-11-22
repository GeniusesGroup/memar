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
Label_Paused = import_module(f'{labels}.Paused').Label_Paused
module = import_module('modules-plugable.knowledge.label.status.services.read-status.read_status')
read_status = module.read_status
POOL = (Label_Queued, Label_Active, Label_Complete)


class ReadStatus(unittest.TestCase):

    def test_the_held_word_of_the_pool_is_read(self) -> None:
        store = Memory(T=Labels((Label_Active.as_label,)))
        word, found = read_status(store, 'T', POOL)
        self.assertTrue(found)
        self.assertIs(word, Label_Active)

    def test_none_held_reads_none_and_not_found(self) -> None:
        word, found = read_status(Memory(), 'T', POOL)
        self.assertIsNone(word)
        self.assertFalse(found)

    def test_a_word_outside_the_pool_is_ignored(self) -> None:
        store = Memory(T=Labels((Label_Paused.as_label,)))
        word, found = read_status(store, 'T', POOL)
        self.assertIsNone(word)
        self.assertFalse(found)

    def test_service_uuid_is_declared(self) -> None:
        self.assertEqual(module.SERVICE_READ, 'a5dff5eb-64bc-5d5c-980d-e83b10ebacb7')
        self.assertEqual(module.SERVICE_UUID, module.SERVICE_READ)


if __name__ == '__main__':
    unittest.main()
