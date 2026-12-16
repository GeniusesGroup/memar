#!/usr/bin/env python3
# For license and copyright information please see the LEGAL file in the code repository
from __future__ import annotations
import importlib.util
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

class Listener:

    def __init__(self) -> None:
        self.events = []

    def event_handler(self, event) -> None:
        self.events.append(event)

class Likeness_Keep_Thresholds(unittest.TestCase):
    """Process: Likeness_Keep response face carries renewal_due / compaction_due."""

    @classmethod
    def setUpClass(cls) -> None:
        store_mod = _load(TOP / 'modules-plugable' / 'mind' / 'language' / 'text' / 'likeness' / 'services' / 'likeness_memory_store.py', 'store_th')
        keep_mod = _load(TOP / 'modules-plugable' / 'mind' / 'language' / 'text' / 'likeness' / 'services' / 'keep-likeness' / 'keep-likeness.py', 'keep_th')
        cls.store_mod = store_mod
        cls.keep_mod = keep_mod

    def test_response_marks_renewal_when_scope_doubled(self) -> None:
        store = self.store_mod.Likeness_Memory_Store()
        keep = self.keep_mod.Likeness_Keep()
        listener = Listener()
        keep.get_response_events().add_event_listener(listener)
        store.put('scope', 'h1', 't1', ('a',))
        store.put('scope', 'h2', 't2', ('b',))
        store.mark_renewed('scope')
        keep.keep('scope', 'h3', 't3', ('c',), store)
        self.assertFalse(listener.events[-1]['renewal_due'])
        keep.keep('scope', 'h4', 't4', ('d',), store)
        self.assertTrue(listener.events[-1]['renewal_due'])
        self.assertEqual(listener.events[-1]['face'], 'response')
        self.assertEqual(listener.events[-1]['service'], 'likeness-keep')

    def test_response_marks_compaction_when_half_retired(self) -> None:
        store = self.store_mod.Likeness_Memory_Store()
        keep = self.keep_mod.Likeness_Keep()
        listener = Listener()
        keep.get_response_events().add_event_listener(listener)
        store.put('scope', 'h1', 't1', ('a',))
        store.put('scope', 'h2', 't2', ('b',))
        store.put('scope', 'h3', 't3', ('c',))
        keep.forget('scope', 'h1', 't1', store)
        self.assertFalse(listener.events[-1]['compaction_due'])
        keep.forget('scope', 'h2', 't2', store)
        self.assertTrue(listener.events[-1]['compaction_due'])

if __name__ == '__main__':
    unittest.main(verbosity=2)
