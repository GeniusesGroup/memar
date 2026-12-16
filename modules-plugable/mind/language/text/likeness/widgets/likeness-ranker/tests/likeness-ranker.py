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

class Likeness_Ranker(unittest.TestCase):
    """Process: Likeness_Ranker.RankText — query text via Terms_From_Text then rank."""

    @classmethod
    def setUpClass(cls) -> None:
        ir = _load(TOP / 'modules-plugable' / 'knowledge' / 'text' / 'lexical-models' / 'ir-words' / 'ir-words.py', 'ir_lr')
        intern = _load(TOP / 'modules-plugable' / 'knowledge' / 'text' / 'likeness' / 'services' / 'intern-term' / 'intern-term.py', 'intern_lr')
        to_labels = _load(TOP / 'modules-plugable' / 'knowledge' / 'text' / 'likeness' / 'widgets' / 'terms-from-text' / 'terms-from-text.py', 'ttl_lr')
        sign = _load(TOP / 'modules-plugable' / 'knowledge' / 'text' / 'likeness' / 'services' / 'sign-text' / 'sign-text.py', 'sign_lr')
        rank = _load(TOP / 'modules-plugable' / 'knowledge' / 'text' / 'likeness' / 'services' / 'rank-likeness' / 'rank-likeness.py', 'rank_lr')
        store_mod = _load(TOP / 'modules-plugable' / 'knowledge' / 'text' / 'likeness' / 'services' / 'likeness_memory_store.py', 'store_lr')
        ranker_mod = _load(TOP / 'modules-plugable' / 'knowledge' / 'text' / 'likeness' / 'widgets' / 'likeness-ranker' / 'likeness-ranker.py', 'ranker_lr')
        cls.store = store_mod.Likeness_Memory_Store()
        cls.store.put('scope', 'h1', 't1', ['shared', 'word'])
        cls.store.put('scope', 'h2', 't2', ['other'])
        cls.ranker = ranker_mod.Likeness_Ranker(
            to_labels.TermsFromText(ir.IRWordsModel(), intern.Intern()),
            sign.sign,
            rank.Likeness_Rank(),
            counts=cls.store,
        )

    def test_ranks_holders_by_shared_labels(self) -> None:
        hits = self.ranker.rank_text('scope', 'shared word here', self.store, excluded=(), limit=10)
        self.assertEqual(hits[0][0], 'h1')

    def test_rank_holder_uses_kept_signatures(self) -> None:
        hits = self.ranker.rank_holder('scope', 'h1', self.store, excluded=(), limit=10)
        self.assertEqual(hits, [])
        self.store.put('scope', 'h3', 't3', [('shared', 1.0)])
        hits = self.ranker.rank_holder('scope', 'h1', self.store, excluded=(), limit=10)
        self.assertEqual(hits[0][0], 'h3')

if __name__ == '__main__':
    unittest.main(verbosity=2)
