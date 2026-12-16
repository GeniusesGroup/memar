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

    def holders(self, scope, text_id):
        return ['h1']

class Text_Index_Bus(unittest.TestCase):
    """Process: Text_Place response EventTarget → Text_Index_Keeper."""

    @classmethod
    def setUpClass(cls) -> None:
        place = _load(TOP / 'modules' / 'mind' / 'language' / 'text' / 'services' / 'place-text' / 'place-text.py', 'place_ib')
        intern = _load(TOP / 'modules-plugable' / 'mind' / 'language' / 'text' / 'likeness' / 'services' / 'intern-term' / 'intern-term.py', 'intern_ib')
        terms = import_module('modules-plugable.mind.language.text.likeness.widgets.terms-from-text.terms-from-text')
        upsert = _load(TOP / 'modules-plugable' / 'mind' / 'language' / 'text' / 'retrieval' / 'services' / 'upsert-text-index-terms' / 'upsert-text-index-terms.py', 'upsert_ib')
        score = _load(TOP / 'modules-plugable' / 'mind' / 'language' / 'text' / 'retrieval' / 'services' / 'score-text-index' / 'term-overlap-score.py', 'score_ib')
        store_mod = _load(TOP / 'modules-plugable' / 'mind' / 'language' / 'text' / 'retrieval' / 'services' / 'text_index_memory_store.py', 'store_ib')
        keeper_mod = _load(TOP / 'modules-plugable' / 'mind' / 'language' / 'text' / 'retrieval' / 'widgets' / 'text-index-keeper' / 'text-index-keeper.py', 'keeper_ib')
        cls.store = store_mod.Text_Index_Memory_Store()
        cls.place = place.Text_Place()
        terms_from_text = terms.TermsFromText(intern.Intern())
        cls.score = score.Term_Overlap_Score(terms_from_text)
        keeper = keeper_mod.Text_Index_Keeper(
            Holders(),
            terms_from_text,
            upsert.Text_Index_Upsert_Terms(),
            cls.store,
            cls.store,
            scope='scope',
        )
        cls.place.get_response_events().add_event_listener(keeper)

    def test_write_through_place_writes_postings(self) -> None:
        self.place.write_text('t1', 'hello world', expect_absent=True)
        self.assertTrue(self.store.has_term_entry('scope', 'h1', 't1'))
        self.assertEqual(self.store.term_surfaces('scope', 'h1', 't1'), {'hello', 'world'})

    def test_remove_through_place_retires_entry(self) -> None:
        self.place.write_text('t2', 'keep me', expect_absent=True)
        self.place.remove_text('t2')
        self.assertFalse(self.store.has_term_entry('scope', 'h1', 't2'))

    def test_reader_observes_write_replacement_and_removal(self) -> None:
        self.place.write_text('lifecycle', 'uniquealpha', expect_absent=True)
        self.assertIn('lifecycle', [hit['id'] for hit in self.score.Invoke('scope', 'uniquealpha', None, self.store, (), 10)])
        self.place.write_text('lifecycle', '!!!', expected=1)
        self.assertNotIn('lifecycle', [hit['id'] for hit in self.score.Invoke('scope', 'uniquealpha', None, self.store, (), 10)])
        self.place.write_text('lifecycle', 'uniquebeta', expected=2)
        self.place.remove_text('lifecycle')
        self.assertNotIn('lifecycle', [hit['id'] for hit in self.score.Invoke('scope', 'uniquebeta', None, self.store, (), 10)])

if __name__ == '__main__':
    unittest.main(verbosity=2)
