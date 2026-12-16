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
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod

class Holders:

    def __init__(self, mapping) -> None:
        self._mapping = mapping

    def holders(self, scope, text_id):
        return list(self._mapping.get((scope, text_id), ()))

class Likeness_Keeper(unittest.TestCase):
    """Process: Likeness_Keeper on Text_Place response — updates the likeness store."""

    @classmethod
    def setUpClass(cls) -> None:
        intern = _load(TOP / 'modules-plugable' / 'mind' / 'language' / 'text' / 'likeness' / 'services' / 'intern-term' / 'intern-term.py', 'intern_lk')
        to_labels = _load(TOP / 'modules-plugable' / 'mind' / 'language' / 'text' / 'likeness' / 'widgets' / 'terms-from-text' / 'terms-from-text.py', 'ttl_lk')
        sign = _load(TOP / 'modules-plugable' / 'mind' / 'language' / 'text' / 'likeness' / 'services' / 'sign-text' / 'sign-text.py', 'sign_lk')
        keep = _load(TOP / 'modules-plugable' / 'mind' / 'language' / 'text' / 'likeness' / 'services' / 'keep-likeness' / 'keep-likeness.py', 'keep_lk')
        store_mod = _load(TOP / 'modules-plugable' / 'mind' / 'language' / 'text' / 'likeness' / 'services' / 'likeness_memory_store.py', 'store_lk')
        keeper_mod = _load(TOP / 'modules-plugable' / 'mind' / 'language' / 'text' / 'likeness' / 'widgets' / 'likeness-keeper' / 'likeness-keeper.py', 'keeper_lk')
        cls.store = store_mod.Likeness_Memory_Store()
        cls.keeper = keeper_mod.Likeness_Keeper(
            Holders({('scope', 't1'): ['h1', 'h2']}),
            to_labels.TermsFromText(intern.Intern()),
            sign.sign,
            keep.Likeness_Keep(),
            cls.store,
            counts=cls.store,
            scope='scope',
        )

    def test_write_response_keeps_a_signature_per_holder(self) -> None:
        self.keeper.event_handler({'face': 'response', 'service': 'text-place', 'verb': 'write', 'name': 't1', 'text': 'hello world', 'created': True})
        self.assertIn(('scope', 'h1', 't1'), self.store.entries)
        self.assertIn(('scope', 'h2', 't1'), self.store.entries)
        self.assertEqual(set(self.store.entries[('scope', 'h1', 't1')]['weights']), {'hello', 'world'})

    def test_remove_response_retires_the_text(self) -> None:
        self.keeper.event_handler({'face': 'response', 'service': 'text-place', 'verb': 'write', 'name': 't1', 'text': 'alpha beta', 'created': True})
        self.keeper.event_handler({'face': 'response', 'service': 'text-place', 'verb': 'remove', 'name': 't1'})
        self.assertTrue(self.store.entries[('scope', 'h1', 't1')]['retired'])
        self.assertTrue(self.store.entries[('scope', 'h2', 't1')]['retired'])
        self.assertEqual(self.store.text_count('scope'), 0)

    def test_write_response_replaces_the_signature(self) -> None:
        self.keeper.event_handler({'face': 'response', 'service': 'text-place', 'verb': 'write', 'name': 't1', 'text': 'one two', 'created': True})
        self.keeper.event_handler({'face': 'response', 'service': 'text-place', 'verb': 'write', 'name': 't1', 'text': 'three four', 'created': False})
        self.assertEqual(set(self.store.entries[('scope', 'h1', 't1')]['weights']), {'three', 'four'})

if __name__ == '__main__':
    unittest.main(verbosity=2)
