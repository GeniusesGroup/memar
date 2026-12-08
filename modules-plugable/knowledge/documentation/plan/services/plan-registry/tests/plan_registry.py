#!/usr/bin/env python3
# For license and copyright information please see the LEGAL file in the code repository
from __future__ import annotations
import sys
import tempfile
import unittest
from importlib import import_module
from pathlib import Path
TESTS = Path(__file__).resolve().parent
TOP = next(p for p in TESTS.parents if (p / 'modules-plugable').is_dir() and (p / 'bundles').is_dir())
sys.path.insert(0, str(TOP / 'bundles' / 'memar' / 'services'))
sys.path.insert(1, str(TOP / 'bundles' / 'memar'))
sys.path.insert(2, str(TOP))
sys.dont_write_bytecode = True
BUDGET_SECONDS = 30
from modules.knowledge.label.primitive.declared_label import DeclaredLabel
from modules.knowledge.label.primitive.label import new_id
plan_registry = import_module('modules-plugable.knowledge.documentation.plan.services.plan-registry.plan_registry')

class PlanRegistry(unittest.TestCase):

    def setUp(self) -> None:
        self.scratch = tempfile.TemporaryDirectory()
        self.addCleanup(self.scratch.cleanup)
        self.project = Path(self.scratch.name)

    def declare(self, word: str) -> None:
        where = self.project / 'work' / 'labels'
        where.mkdir(parents=True, exist_ok=True)
        name = 'Label_' + ''.join(part[:1].upper() + part[1:] for part in word.split('-'))
        (where / f'{name}.py').write_text(
            'from modules.knowledge.label.primitive.declared_label import DeclaredLabel\n'
            'from modules.knowledge.content.labels.Topic import Label_Topic\n\n'
            f'class {name}(DeclaredLabel):\n'
            f'    title = {word!r}\n'
            f'    id = {new_id()!r}\n'
            '    labels = (Label_Topic,)\n', encoding='utf-8')

    def test_without_a_project_the_registry_holds_only_task_content_topics(self) -> None:
        held = plan_registry.read(None)
        self.assertIn('Topic', held.registry.kinds)
        self.assertEqual(held.registry.plain, ())
        self.assertEqual(held.declarations, ())

    def test_a_folder_that_is_not_there_is_a_project_with_no_declaration(self) -> None:
        held = plan_registry.read(self.project / 'absent')
        self.assertEqual(held.declarations, ())

    def test_the_words_the_modules_of_the_project_declare_are_in_the_registry_with_their_files(self) -> None:
        self.declare('khayyam-lsp')
        held = plan_registry.read(self.project)
        label, fresh = held.registry.resolve('Topic=khayyam-lsp')
        self.assertIsNone(fresh)
        self.assertEqual(label.title, 'khayyam-lsp')
        self.assertEqual([item.source.name for item in held.declarations], ['Label_KhayyamLsp.py'])

    def test_reading_again_declares_nothing_twice(self) -> None:
        self.declare('docs-again')
        plan_registry.read(self.project)
        held = len(DeclaredLabel.all_declared())
        plan_registry.read(self.project)
        self.assertEqual(len(DeclaredLabel.all_declared()), held)

    def test_nothing_is_kept_between_reads_so_a_word_declared_meanwhile_is_seen(self) -> None:
        before = plan_registry.read(self.project)
        self.assertIsNotNone(before.registry.resolve('Topic=written-meanwhile')[1])
        self.declare('written-meanwhile')
        after = plan_registry.read(self.project)
        self.assertIsNone(after.registry.resolve('Topic=written-meanwhile')[1])

    def test_the_registry_of_a_front_is_the_registry_of_the_project_it_names(self) -> None:
        self.declare('named-by-front')
        registry = plan_registry.registry_of({'project': str(self.project)})
        self.assertIsNone(registry.resolve('Topic=named-by-front')[1])
        self.assertEqual(plan_registry.registry_of(None).kinds.keys(), plan_registry.read(None).registry.kinds.keys())

if __name__ == '__main__':
    unittest.main(verbosity=2)
