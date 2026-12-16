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

class Upsert_Text_Index_Fields(unittest.TestCase):
    """Process: Text_Index_Upsert_Fields.Do — writes typed field values via Field_Values.Replace."""

    @classmethod
    def setUpClass(cls) -> None:
        store_mod = _load(TOP / 'modules-plugable' / 'mind' / 'language' / 'text' / 'retrieval' / 'services' / 'text_index_memory_store.py', 'store_uf')
        upsert_mod = _load(TOP / 'modules-plugable' / 'mind' / 'language' / 'text' / 'retrieval' / 'services' / 'upsert-text-index-fields' / 'upsert-text-index-fields.py', 'upsert_uf')
        cls.store = store_mod.Text_Index_Memory_Store()
        cls.upsert = upsert_mod.Text_Index_Upsert_Fields()

    def test_do_replaces_field_values(self) -> None:
        self.upsert.Invoke('scope', 'h1', 't1', {'project': {'p1'}}, self.store)
        self.assertEqual(self.store.get_field_value_count('scope', 'h1', 't1', 'project'), 1)
        self.assertEqual(self.store.get_field_value_at('scope', 'h1', 't1', 'project', 0), 'p1')

if __name__ == '__main__':
    unittest.main(verbosity=2)
