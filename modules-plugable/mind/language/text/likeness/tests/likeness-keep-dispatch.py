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

class Likeness_Keep_Dispatch(unittest.TestCase):
    """Process: Keep response compaction_due → Compact removes retired entries."""

    @classmethod
    def setUpClass(cls) -> None:
        store_mod = _load(TOP / 'modules-plugable' / 'mind' / 'language' / 'text' / 'likeness' / 'services' / 'likeness_memory_store.py', 'store_kd')
        keep_mod = _load(TOP / 'modules-plugable' / 'mind' / 'language' / 'text' / 'likeness' / 'services' / 'keep-likeness' / 'keep-likeness.py', 'keep_kd')
        compact_mod = _load(TOP / 'modules-plugable' / 'mind' / 'language' / 'text' / 'likeness' / 'services' / 'compact-likeness' / 'compact-likeness.py', 'compact_kd')
        cls.store = store_mod.Likeness_Memory_Store()
        cls.keep = keep_mod.Likeness_Keep()
        cls.compact = compact_mod.Likeness_Compact(cls.store)
        cls.keep.get_response_events().add_event_listener(cls.compact)

    def test_compaction_due_clears_retired(self) -> None:
        self.store.put('scope', 'h1', 't1', [('a', 1.0)])
        self.store.put('scope', 'h2', 't2', [('b', 1.0)])
        self.store.put('scope', 'h3', 't3', [('c', 1.0)])
        self.keep.forget('scope', 'h1', 't1', self.store)
        self.keep.forget('scope', 'h2', 't2', self.store)
        self.assertNotIn(('scope', 'h1', 't1'), self.store.entries)
        self.assertNotIn(('scope', 'h2', 't2'), self.store.entries)
        self.assertIn(('scope', 'h3', 't3'), self.store.entries)

if __name__ == '__main__':
    unittest.main(verbosity=2)
