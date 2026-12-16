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

class Likeness_Compact(unittest.TestCase):
    """Process: Likeness_Compact.Do / EventHandler — removes retired entries of a scope."""

    @classmethod
    def setUpClass(cls) -> None:
        store_mod = _load(TOP / 'modules-plugable' / 'mind' / 'language' / 'text' / 'likeness' / 'services' / 'likeness_memory_store.py', 'store_cp')
        compact_mod = _load(TOP / 'modules-plugable' / 'mind' / 'language' / 'text' / 'likeness' / 'services' / 'compact-likeness' / 'compact-likeness.py', 'compact_cp')
        cls.store = store_mod.Likeness_Memory_Store()
        cls.compact = compact_mod.Likeness_Compact(cls.store)

    def test_do_removes_retired_entries(self) -> None:
        self.store.put('scope', 'h1', 't1', ('a',))
        self.store.put('scope', 'h2', 't2', ('b',))
        self.store.forget('scope', 'h1', 't1')
        self.compact.Invoke({'scope': 'scope', 'store': self.store})
        self.assertNotIn(('scope', 'h1', 't1'), self.store.entries)
        self.assertIn(('scope', 'h2', 't2'), self.store.entries)

    def test_event_handler_removes_retired(self) -> None:
        self.store.put('scope', 'h1', 't1', ('a',))
        self.store.forget_text('scope', 't1')
        self.compact.event_handler({
            'face': 'response',
            'service': 'likeness-keep',
            'verb': 'forget-text',
            'scope': 'scope',
            'renewal_due': False,
            'compaction_due': True,
        })
        self.assertNotIn(('scope', 'h1', 't1'), self.store.entries)

if __name__ == '__main__':
    unittest.main(verbosity=2)
