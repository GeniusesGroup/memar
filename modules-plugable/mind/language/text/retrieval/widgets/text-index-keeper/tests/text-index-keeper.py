#!/usr/bin/env python3
# For license and copyright information please see the LEGAL file in the code repository
from __future__ import annotations
import importlib.util
from importlib import import_module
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

class Text_Index_Keeper(unittest.TestCase):
    """Text_Index_Keeper updates derived term postings on Text_Place responses."""

    @classmethod
    def setUpClass(cls) -> None:
        intern = _load(TOP / 'modules-plugable' / 'mind' / 'language' / 'text' / 'likeness' / 'services' / 'intern-term' / 'intern-term.py', 'intern_ik')
        terms = import_module('modules-plugable.mind.language.text.likeness.widgets.terms-from-text.terms-from-text')
        upsert = _load(TOP / 'modules-plugable' / 'mind' / 'language' / 'text' / 'retrieval' / 'services' / 'upsert-text-index-terms' / 'upsert-text-index-terms.py', 'upsert_ik')
        store_mod = _load(TOP / 'modules-plugable' / 'mind' / 'language' / 'text' / 'retrieval' / 'services' / 'text_index_memory_store.py', 'store_ik')
        keeper_mod = _load(TOP / 'modules-plugable' / 'mind' / 'language' / 'text' / 'retrieval' / 'widgets' / 'text-index-keeper' / 'text-index-keeper.py', 'keeper_ik')
        cls.store = store_mod.Text_Index_Memory_Store()
        cls.keeper = keeper_mod.Text_Index_Keeper(
            Holders({('scope', 't1'): ['h1']}),
            terms.TermsFromText(intern.Intern()),
            upsert.Text_Index_Upsert_Terms(),
            cls.store,
            cls.store,
            scope='scope',
        )

    def test_write_response_writes_term_postings(self) -> None:
        self.keeper.event_handler({'face': 'response', 'service': 'text-place', 'verb': 'write', 'name': 't1', 'text': 'hello world', 'created': True})
        self.assertTrue(self.store.has_term_entry('scope', 'h1', 't1'))
        self.assertEqual(self.store.term_surfaces('scope', 'h1', 't1'), {'hello', 'world'})

    def test_remove_response_retires_the_text(self) -> None:
        self.keeper.event_handler({'face': 'response', 'service': 'text-place', 'verb': 'write', 'name': 't1', 'text': 'keep me', 'created': True})
        self.keeper.event_handler({'face': 'response', 'service': 'text-place', 'verb': 'remove', 'name': 't1'})
        self.assertFalse(self.store.has_term_entry('scope', 'h1', 't1'))

    def test_write_response_replaces_terms(self) -> None:
        self.keeper.event_handler({'face': 'response', 'service': 'text-place', 'verb': 'write', 'name': 't1', 'text': 'old word', 'created': True})
        self.keeper.event_handler({'face': 'response', 'service': 'text-place', 'verb': 'write', 'name': 't1', 'text': 'new word', 'created': False})
        self.assertEqual(self.store.term_surfaces('scope', 'h1', 't1'), {'new', 'word'})

    def test_write_without_terms_clears_old_postings(self) -> None:
        self.keeper.event_handler({'face': 'response', 'service': 'text-place', 'verb': 'write', 'name': 't1', 'text': 'old word'})
        self.keeper.event_handler({'face': 'response', 'service': 'text-place', 'verb': 'write', 'name': 't1', 'text': '!!!'})
        self.assertEqual(self.store.term_surfaces('scope', 'h1', 't1'), set())

    def test_term_replacement_preserves_other_scopes_holders_and_labels(self) -> None:
        from modules.knowledge.label.primitive.label import Label
        terms = self.keeper._terms_from_text.from_text('shared word')
        label = Label('declared', '19700101-T000000.000000000Z-0000000000000001')
        self.store.replace('term-test', 'h1', 't', [label])
        self.store.replace_terms('term-test', 'h1', 't', terms)
        self.store.replace_terms('term-test', 'h2', 't', terms)
        self.store.replace_terms('other-scope', 'h1', 't', terms)
        self.store.replace_terms('term-test', 'h1', 't', [])
        self.assertEqual(self.store.get_term_posting_count('term-test', terms[0]), 1)
        self.assertEqual(self.store.get_term_posting_count('other-scope', terms[0]), 1)
        self.assertEqual(self.store.label_titles('term-test', 'h1', 't'), {'declared'})

if __name__ == '__main__':
    unittest.main(verbosity=2)
