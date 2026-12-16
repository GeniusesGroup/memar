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

class Likeness_Text_Bus(unittest.TestCase):
    """Process: Text_Place response EventTarget → Likeness_Keeper."""

    @classmethod
    def setUpClass(cls) -> None:
        place = _load(TOP / 'modules' / 'mind' / 'language' / 'text' / 'services' / 'place-text' / 'place-text.py', 'place_bus')
        intern = _load(TOP / 'modules-plugable' / 'mind' / 'language' / 'text' / 'likeness' / 'services' / 'intern-term' / 'intern-term.py', 'intern_bus')
        to_labels = _load(TOP / 'modules-plugable' / 'mind' / 'language' / 'text' / 'likeness' / 'widgets' / 'terms-from-text' / 'terms-from-text.py', 'ttl_bus')
        sign = _load(TOP / 'modules-plugable' / 'mind' / 'language' / 'text' / 'likeness' / 'services' / 'sign-text' / 'sign-text.py', 'sign_bus')
        keep = _load(TOP / 'modules-plugable' / 'mind' / 'language' / 'text' / 'likeness' / 'services' / 'keep-likeness' / 'keep-likeness.py', 'keep_bus')
        store_mod = _load(TOP / 'modules-plugable' / 'mind' / 'language' / 'text' / 'likeness' / 'services' / 'likeness_memory_store.py', 'store_bus')
        keeper_mod = _load(TOP / 'modules-plugable' / 'mind' / 'language' / 'text' / 'likeness' / 'widgets' / 'likeness-keeper' / 'likeness-keeper.py', 'keeper_bus')
        cls.store = store_mod.Likeness_Memory_Store()
        cls.place = place.Text_Place()
        keeper = keeper_mod.Likeness_Keeper(
            Holders(),
            to_labels.TermsFromText(intern.Intern()),
            sign.sign,
            keep.Likeness_Keep(),
            cls.store,
            counts=cls.store,
            scope='scope',
        )
        cls.place.get_response_events().add_event_listener(keeper)

    def test_write_through_place_keeps_signature(self) -> None:
        self.place.write_text('t1', 'alpha beta', expect_absent=True)
        self.assertEqual(set(self.store.entries[('scope', 'h-t1', 't1')]['weights']), {'alpha', 'beta'})

    def test_remove_through_place_retires_signature(self) -> None:
        self.place.write_text('t2', 'gamma delta', expect_absent=True)
        self.place.remove_text('t2')
        self.assertTrue(self.store.entries[('scope', 'h-t2', 't2')]['retired'])

if __name__ == '__main__':
    unittest.main(verbosity=2)
