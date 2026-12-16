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

class Text_Find_Holders(unittest.TestCase):
    """Process: Text_Find_Holders.Find — query via bound score over the index store."""

    @classmethod
    def setUpClass(cls) -> None:
        intern = _load(TOP / 'modules-plugable' / 'mind' / 'language' / 'text' / 'likeness' / 'services' / 'intern-term' / 'intern-term.py', 'intern_fh')
        terms = import_module('modules-plugable.mind.language.text.likeness.widgets.terms-from-text.terms-from-text')
        store_mod = _load(TOP / 'modules-plugable' / 'mind' / 'language' / 'text' / 'retrieval' / 'services' / 'text_index_memory_store.py', 'store_fh')
        score_mod = _load(TOP / 'modules-plugable' / 'mind' / 'language' / 'text' / 'retrieval' / 'services' / 'score-text-index' / 'term-overlap-score.py', 'score_fh')
        find_mod = _load(TOP / 'modules-plugable' / 'mind' / 'language' / 'text' / 'retrieval' / 'widgets' / 'text-find-holders' / 'text-find-holders.py', 'find_fh')
        cls.store = store_mod.Text_Index_Memory_Store()
        ttl = terms.TermsFromText(intern.Intern())
        terms = ttl.from_text('shared word')
        cls.store.replace_terms('scope', 'h1', 't1', terms)
        cls.store.replace_terms('scope', 'h2', 't2', ttl.from_text('other'))
        cls.find = find_mod.Text_Find_Holders()
        cls.score = score_mod.Term_Overlap_Score(ttl)

    def test_finds_holder_with_overlapping_terms(self) -> None:
        hits = self.find.find('scope', 'shared word query', preds=None, index=self.store, score=self.score, excluded=(), limit=10)
        self.assertEqual(hits[0]['holder'], 'h1')
        self.assertEqual(hits[0]['id'], 't1')

    def test_typed_include_and_exclude_predicates_filter_posting_candidates(self) -> None:
        store_mod = _load(TOP / 'modules-plugable' / 'mind' / 'language' / 'text' / 'retrieval' / 'services' / 'text_index_memory_store.py', 'store_pred_fh')
        store = store_mod.Text_Index_Memory_Store()
        terms = self.score._terms_from_text.from_text('shared word')
        store.replace_terms('scope', 'included', 't1', terms)
        store.replace_fields('scope', 'included', 't1', {'project': {'p1'}})
        store.replace_terms('scope', 'other-project', 't2', terms)
        store.replace_fields('scope', 'other-project', 't2', {'project': {'p2'}})
        store.replace_terms('scope', 'missing-field', 't3', terms)
        include = [{'key': 'project', 'values': {'p1'}}]
        exclude = [{'key': 'project', 'exclude': True, 'values': {'p2'}}]

        included = self.find.find('scope', 'shared', include, store, self.score, (), 10)
        excluded = self.find.find('scope', 'shared', exclude, store, self.score, (), 10)

        self.assertEqual([hit['holder'] for hit in included], ['included'])
        self.assertEqual({hit['holder'] for hit in excluded}, {'included', 'missing-field'})

    def test_score_reads_query_postings_and_does_not_iterate_entry_map(self) -> None:
        store_mod = _load(TOP / 'modules-plugable' / 'mind' / 'language' / 'text' / 'retrieval' / 'services' / 'text_index_memory_store.py', 'store_posting_fh')
        store = store_mod.Text_Index_Memory_Store()
        store.replace_terms('scope', 'target', 't1', self.score._terms_from_text.from_text('shared'))

        class NoIteration(dict):
            def items(self):
                raise AssertionError('scoring must read query postings, not scan entries')

        store.term_entries = NoIteration(store.term_entries)
        hits = self.find.find('scope', 'shared', None, store, self.score, (), 10)
        self.assertEqual([(hit['holder'], hit['id']) for hit in hits], [('target', 't1')])

    def test_postings_distinguish_labels_with_the_same_title(self) -> None:
        store_mod = _load(TOP / 'modules-plugable' / 'mind' / 'language' / 'text' / 'retrieval' / 'services' / 'text_index_memory_store.py', 'store_identity_fh')
        label = import_module('modules.knowledge.label.primitive.label').Label
        store = store_mod.Text_Index_Memory_Store()
        first = label('same', '19700101-T000000.000000000Z-0000000000000001')
        second = label('same', '19700101-T000000.000000000Z-0000000000000002')
        store.replace('scope', 'holder', 'text', (first,))
        self.assertEqual(store.get_label_posting_count('scope', first), 1)
        self.assertEqual(store.get_label_posting_count('scope', second), 0)

if __name__ == '__main__':
    unittest.main(verbosity=2)
