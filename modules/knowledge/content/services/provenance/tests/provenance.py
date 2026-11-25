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
_m = import_module('modules.knowledge.content.services.provenance.provenance')
model_user = _m.model_user
for_model_produced = _m.for_model_produced
AdaptorAsUser = _m.AdaptorAsUser
header_fields = _m.header_fields


class ModelUser(unittest.TestCase):

    def test_family_is_stable_across_versions(self) -> None:
        self.assertEqual(model_user('acme-writer', '1.0'), model_user('acme-writer', '2.0'))

    def test_adaptor_name_is_refused_as_user(self) -> None:
        with self.assertRaises(AdaptorAsUser):
            model_user('cursor')
        with self.assertRaises(AdaptorAsUser):
            for_model_produced(family='cli', model_version='x', bag_content_ids=('a',), adaptor='cli')


class ProvenanceFields(unittest.TestCase):

    def test_keeps_authorship_bag_adaptor_and_version(self) -> None:
        att = for_model_produced(
            family='acme-writer',
            model_version='2026-11-01',
            bag_content_ids=('t:1', 't:2'),
            adaptor='cursor',
        )
        self.assertEqual(att.user_id, model_user('acme-writer'))
        self.assertEqual(att.model_version, '2026-11-01')
        self.assertEqual(att.bag_content_ids, ('t:1', 't:2'))
        self.assertEqual(att.adaptor, 'cursor')
        fields = header_fields(att)
        self.assertEqual(fields['author'], att.user_id)
        self.assertEqual(fields['model_version'], '2026-11-01')
        self.assertEqual(fields['bag_content_ids'], 't:1,t:2')
        self.assertEqual(fields['adaptor'], 'cursor')
        self.assertNotEqual(fields['author'], 'cursor')

    def test_cursor_is_never_the_author_user(self) -> None:
        att = for_model_produced(family='acme-writer', model_version='1', bag_content_ids=(), adaptor='Cursor')
        self.assertNotEqual(att.user_id.lower(), 'cursor')
        self.assertEqual(att.adaptor.lower(), 'cursor')


if __name__ == '__main__':
    unittest.main(verbosity=2)
