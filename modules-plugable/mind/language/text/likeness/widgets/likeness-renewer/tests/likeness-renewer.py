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

    def holders(self, scope, text_id):
        return [f'h-{text_id}']

class Source:

    def texts(self, scope):
        return [('t1', 'alpha beta'), ('t2', 'gamma')]

class Likeness_Renewer(unittest.TestCase):
    """Process: Likeness_Renewer.EventHandler — renews signatures for a scope from source."""

    @classmethod
    def setUpClass(cls) -> None:
        intern = _load(TOP / 'modules-plugable' / 'mind' / 'language' / 'text' / 'likeness' / 'services' / 'intern-term' / 'intern-term.py', 'intern_rn')
        to_labels = _load(TOP / 'modules-plugable' / 'mind' / 'language' / 'text' / 'likeness' / 'widgets' / 'terms-from-text' / 'terms-from-text.py', 'ttl_rn')
        sign = _load(TOP / 'modules-plugable' / 'mind' / 'language' / 'text' / 'likeness' / 'services' / 'sign-text' / 'sign-text.py', 'sign_rn')
        keep = _load(TOP / 'modules-plugable' / 'mind' / 'language' / 'text' / 'likeness' / 'services' / 'keep-likeness' / 'keep-likeness.py', 'keep_rn')
        store_mod = _load(TOP / 'modules-plugable' / 'mind' / 'language' / 'text' / 'likeness' / 'services' / 'likeness_memory_store.py', 'store_rn')
        keeper_mod = _load(TOP / 'modules-plugable' / 'mind' / 'language' / 'text' / 'likeness' / 'widgets' / 'likeness-keeper' / 'likeness-keeper.py', 'keeper_rn')
        renewer_mod = _load(TOP / 'modules-plugable' / 'mind' / 'language' / 'text' / 'likeness' / 'widgets' / 'likeness-renewer' / 'likeness-renewer.py', 'renewer_rn')
        cls.store = store_mod.Likeness_Memory_Store()
        keeper = keeper_mod.Likeness_Keeper(
            Holders(),
            to_labels.TermsFromText(intern.Intern()),
            sign.sign,
            keep.Likeness_Keep(),
            cls.store,
            counts=cls.store,
            scope='scope',
        )
        cls.renewer = renewer_mod.Likeness_Renewer(keeper, Source(), cls.store)

    def test_renewal_signs_every_source_text(self) -> None:
        self.renewer.event_handler({
            'face': 'response',
            'service': 'likeness-keep',
            'verb': 'keep',
            'scope': 'scope',
            'renewal_due': True,
            'compaction_due': False,
        })
        self.assertEqual(set(self.store.entries[('scope', 'h-t1', 't1')]['weights']), {'alpha', 'beta'})
        self.assertEqual(set(self.store.entries[('scope', 'h-t2', 't2')]['weights']), {'gamma'})
        self.assertEqual(self.store.renewed_at['scope'], 2)

if __name__ == '__main__':
    unittest.main(verbosity=2)
