#!/usr/bin/env python3
# For license and copyright information please see the LEGAL file in the code repository
from __future__ import annotations
from importlib import import_module
import sys
import unittest
from pathlib import Path
TESTS = Path(__file__).resolve().parent
SCRIPTS = next(p for p in TESTS.parents if (p / 'modules-plugable').is_dir() and (p / 'bundles').is_dir()) / 'bundles' / 'memar'
sys.path.insert(0, str(SCRIPTS / 'services'))
sys.path.insert(1, str(SCRIPTS))
sys.path.insert(2, str(SCRIPTS.parent.parent))
sys.dont_write_bytecode = True
BUDGET_SECONDS = 5
_m = import_module('modules.knowledge.content.services.prepare.prepare')
PreparationStore = _m.PreparationStore
prepare_normalized = _m.prepare_normalized
prepare_tokens = _m.prepare_tokens
source_hash = _m.source_hash
KIND_NORMALIZED = _m.KIND_NORMALIZED_TEXT
KIND_TOKENS = _m.KIND_TOKEN_IDS


class Prepare(unittest.TestCase):

    def test_normalized_artifact_is_not_content(self) -> None:
        store = PreparationStore()
        art = prepare_normalized(store, 'c1', 'Café\n', 'normalize-1')
        self.assertFalse(art.is_content)
        self.assertEqual(art.kind, KIND_NORMALIZED)
        self.assertEqual(art.content_id, 'c1')
        self.assertNotEqual(art.artifact_id, 'c1')

    def test_valid_lookup_hits_when_hash_matches(self) -> None:
        store = PreparationStore()
        text = 'hello world'
        prepare_normalized(store, 'c1', text, 'normalize-1')
        found = store.get_valid('c1', KIND_NORMALIZED, text, 'normalize-1')
        self.assertIsNotNone(found)
        assert found is not None
        self.assertEqual(found.prepared_from_hash, source_hash(text))

    def test_changed_text_invalidates(self) -> None:
        store = PreparationStore()
        prepare_normalized(store, 'c1', 'v1', 'normalize-1')
        self.assertIsNone(store.get_valid('c1', KIND_NORMALIZED, 'v2', 'normalize-1'))
        removed = store.invalidate_mismatched('c1', 'v2')
        self.assertGreaterEqual(removed, 1)

    def test_tokens_and_normalized_coexist_on_one_content(self) -> None:
        store = PreparationStore()
        text = 'a b a'
        prepare_normalized(store, 'c1', text, 'normalize-1')
        tokens = prepare_tokens(store, 'c1', text, 'tokens-1')
        self.assertEqual(tokens.kind, KIND_TOKENS)
        self.assertIsInstance(tokens.body, tuple)
        self.assertEqual(len(store.list_for('c1')), 2)

    def test_prepare_does_not_mint_a_sibling_content_id(self) -> None:
        store = PreparationStore()
        art = prepare_normalized(store, 'c1', 'x', 'normalize-1')
        self.assertTrue(art.artifact_id.startswith('prep:'))
        self.assertFalse(art.artifact_id.startswith('c'))


if __name__ == '__main__':
    unittest.main(verbosity=2)
