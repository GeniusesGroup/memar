#!/usr/bin/env python3
# For license and copyright information please see the LEGAL file in the code repository
from __future__ import annotations
import sys
import unittest
from importlib import import_module
from pathlib import Path
TESTS = Path(__file__).resolve().parent
TOP = next(p for p in TESTS.parents if (p / 'modules-plugable').is_dir() and (p / 'bundles').is_dir())
sys.path.insert(0, str(TOP / 'bundles' / 'memar' / 'services'))
sys.path.insert(1, str(TOP / 'bundles' / 'memar'))
sys.path.insert(2, str(TOP))
sys.dont_write_bytecode = True
BUDGET_SECONDS = 20
import uuid
_scratch = import_module('modules.process.test.services.test_scratch')
declared = import_module('modules.knowledge.label.services.declarations').declared
DeclaredLabel = import_module('modules.knowledge.label.primitive.declared_label').DeclaredLabel
WORD = 'idempotent_probe'

class Declared(unittest.TestCase):

    def setUp(self) -> None:
        self.project = _scratch.suite_scratch() / f'declared-{uuid.uuid4().hex}'
        folder = self.project / 'module' / 'labels'
        folder.mkdir(parents=True)
        (folder / 'Probe.py').write_text(
            'from modules.knowledge.label.primitive.declared_label import DeclaredLabel\n'
            'class Label_Probe(DeclaredLabel):\n'
            f"    title = '{WORD}'\n"
            "    id = '01a14a04-0000-7000-8000-000000000001'\n"
            '    labels = ()\n', encoding='utf-8', newline='\n')

    def tearDown(self) -> None:
        _scratch.remove_tree(self.project)

    def test_the_labels_a_project_declares_are_found(self) -> None:
        found = declared(self.project)
        self.assertEqual([item.definition.label.title for item in found], [WORD])

    def test_asking_again_gives_the_same_labels_and_declares_nothing_twice(self) -> None:
        first = declared(self.project)
        held = len(DeclaredLabel.all_declared())
        second = declared(self.project)
        third = declared(self.project)
        self.assertEqual([item.definition for item in second], [item.definition for item in first])
        self.assertEqual([item.definition for item in third], [item.definition for item in first])
        self.assertEqual(len(DeclaredLabel.all_declared()), held)

    def test_a_label_is_found_in_the_registry_once(self) -> None:
        declared(self.project)
        declared(self.project)
        found = [member for member in DeclaredLabel.all_declared() if member.title == WORD]
        self.assertEqual(len(found), 1)

if __name__ == '__main__':
    unittest.main(verbosity=2)
