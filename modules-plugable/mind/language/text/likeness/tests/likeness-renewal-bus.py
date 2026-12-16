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
        return [('t1', 'alpha'), ('t2', 'beta')]

class Likeness_Renewal_Bus(unittest.TestCase):
    """Process: Likeness_Keep response renewal_due → Renewer → Keeper."""

    @classmethod
    def setUpClass(cls) -> None:
        intern = _load(TOP / 'modules-plugable' / 'mind' / 'language' / 'text' / 'likeness' / 'services' / 'intern-term' / 'intern-term.py', 'intern_rb')
        to_labels = _load(TOP / 'modules-plugable' / 'mind' / 'language' / 'text' / 'likeness' / 'widgets' / 'terms-from-text' / 'terms-from-text.py', 'ttl_rb')
        sign = _load(TOP / 'modules-plugable' / 'mind' / 'language' / 'text' / 'likeness' / 'services' / 'sign-text' / 'sign-text.py', 'sign_rb')
        keep_mod = _load(TOP / 'modules-plugable' / 'mind' / 'language' / 'text' / 'likeness' / 'services' / 'keep-likeness' / 'keep-likeness.py', 'keep_rb')
        store_mod = _load(TOP / 'modules-plugable' / 'mind' / 'language' / 'text' / 'likeness' / 'services' / 'likeness_memory_store.py', 'store_rb')
        keeper_mod = _load(TOP / 'modules-plugable' / 'mind' / 'language' / 'text' / 'likeness' / 'widgets' / 'likeness-keeper' / 'likeness-keeper.py', 'keeper_rb')
        renewer_mod = _load(TOP / 'modules-plugable' / 'mind' / 'language' / 'text' / 'likeness' / 'widgets' / 'likeness-renewer' / 'likeness-renewer.py', 'renewer_rb')
        cls.store = store_mod.Likeness_Memory_Store()
        cls.keep = keep_mod.Likeness_Keep()
        keeper = keeper_mod.Likeness_Keeper(
            Holders(),
            to_labels.TermsFromText(intern.Intern()),
            sign.sign,
            cls.keep,
            cls.store,
            counts=cls.store,
            scope='scope',
        )
        renewer = renewer_mod.Likeness_Renewer(keeper, Source(), cls.store)
        cls.keep.get_response_events().add_event_listener(renewer)

    def test_doubling_triggers_renewal_pass(self) -> None:
        self.store.put('scope', 'h-seed', 'seed', [('seed', 1.0)])
        self.store.mark_renewed('scope')
        # One kept text → two doubles the baseline and fires renewal_due once.
        self.keep.keep('scope', 'h-x', 'x', [('x', 1.0)], self.store)
        self.assertEqual(set(self.store.entries[('scope', 'h-t1', 't1')]['weights']), {'alpha'})
        self.assertEqual(set(self.store.entries[('scope', 'h-t2', 't2')]['weights']), {'beta'})
        # seed + x + two source texts after the pass
        self.assertEqual(self.store.renewed_at['scope'], 4)

if __name__ == '__main__':
    unittest.main(verbosity=2)
