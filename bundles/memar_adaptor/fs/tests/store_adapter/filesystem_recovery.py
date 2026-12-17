#!/usr/bin/env python3
# For license and copyright information please see the LEGAL file in the code repository
from __future__ import annotations
from contextlib import contextmanager, nullcontext
from importlib import import_module
from pathlib import Path
import sys
import unittest
from unittest.mock import Mock

TOP = next(p for p in Path(__file__).resolve().parents if (p / 'modules-plugable').is_dir() and (p / 'bundles').is_dir())
for path in (TOP / 'bundles' / 'memar' / 'services', TOP):
    if str(path) not in sys.path:
        sys.path.insert(0, str(path))
sys.dont_write_bytecode = True
_files = import_module('bundles.memar_adaptor.fs.services.store_adapter.filesystem')
TIER = 'unit'
BUDGET_SECONDS = 10

class BindingIdentity(unittest.TestCase):

    def test_same_binding_compares_physical_roots(self) -> None:
        left = _files.Filesystem_Memory_Binding.__new__(_files.Filesystem_Memory_Binding)
        right = _files.Filesystem_Memory_Binding.__new__(_files.Filesystem_Memory_Binding)
        left.resource_key = 'one'
        right.resource_key = 'one'
        self.assertTrue(left.same_binding(right))
        right.resource_key = 'two'
        self.assertFalse(left.same_binding(right))

class AtomicSnapshot(unittest.TestCase):

    def test_snapshot_is_immutable_and_detached(self) -> None:
        medium = _files._Medium.__new__(_files._Medium)
        medium.name, medium.generation, medium.values = b'12345678', 1, {b'a': b'old'}
        medium.current = lambda: nullcontext()
        snapshot = medium.snapshot()
        medium.values[b'a'] = b'new'
        self.assertEqual(snapshot.get((b'a', b'missing')), (b'old', None))
        self.assertEqual(snapshot.keys(), (b'a',))
        self.assertEqual(snapshot.revision, b'12345678' + (1).to_bytes(8, 'big'))

    def test_commit_refuses_a_stale_snapshot_before_writing(self) -> None:
        medium = _files._Medium.__new__(_files._Medium)
        medium.name, medium.generation, medium.values = b'12345678', 1, {b'a': b'old'}
        medium.current = lambda: nullcontext()
        medium.write = Mock()
        snapshot = medium.snapshot()
        medium.generation += 1
        self.assertFalse(medium.commit(snapshot, ((b'a', b'new'),)))
        medium.write.assert_not_called()

    def test_commit_writes_once_under_the_current_lock(self) -> None:
        medium = _files._Medium.__new__(_files._Medium)
        medium.name, medium.generation, medium.values = b'12345678', 1, {b'a': b'old'}
        events = []

        @contextmanager
        def current():
            events.append('locked')
            yield
            events.append('unlocked')

        medium.current = current
        medium.write = lambda pairs: events.append(pairs)
        snapshot = medium.snapshot()
        events.clear()
        writes = ((b'a', b'new'),)
        self.assertTrue(medium.commit(snapshot, writes))
        self.assertEqual(events, ['locked', writes, 'unlocked'])

class RecoveryLock(unittest.TestCase):

    def test_refresh_holds_writer_before_reading_and_during_snapshot(self) -> None:
        events = []

        @contextmanager
        def lock(name):
            events.append('enter ' + name)
            try:
                yield
            finally:
                events.append('exit ' + name)

        medium = _files._Medium.__new__(_files._Medium)
        medium.writer = lock('writer')
        medium.reading = lock('reading')
        medium.bring_up_to_date = lambda: events.append('refresh')
        with medium.current():
            events.append('snapshot')
        self.assertEqual(events, ['enter writer', 'enter reading', 'refresh', 'snapshot', 'exit reading', 'exit writer'])

    def test_missing_state_does_not_hide_an_uncommitted_journal(self) -> None:
        medium = _files._Medium.__new__(_files._Medium)
        medium.generation = 0
        medium.values = {}
        medium._state_file = Mock(return_value=Mock(exists=Mock(return_value=False)))
        medium._journal_file = Mock(return_value=Mock(exists=Mock(return_value=True)))
        medium._load = Mock()
        medium.bring_up_to_date()
        medium._load.assert_called_once_with()

    def test_journal_is_recovered_when_saved_generation_is_unchanged(self) -> None:
        medium = _files._Medium.__new__(_files._Medium)
        medium.name = b'12345678'
        medium.generation = 4
        medium._state_file = Mock(return_value=Mock(
            exists=Mock(return_value=True),
            get_fresh_file_data=Mock(return_value=medium.name + medium.generation.to_bytes(8, 'big'))))
        medium._journal_file = Mock(return_value=Mock(exists=Mock(return_value=True)))
        medium._load = Mock()
        medium.bring_up_to_date()
        medium._load.assert_called_once_with()

if __name__ == '__main__':
    unittest.main()
