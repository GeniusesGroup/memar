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
from modules.knowledge.label.primitive.label import new_id
plan_registry = import_module('modules-plugable.knowledge.documentation.plan.services.plan-registry.plan_registry')
plan_label = import_module('modules-plugable.knowledge.documentation.plan.widgets.plan-label.plan-label')

class PlanLabel(unittest.TestCase):

    def setUp(self) -> None:
        self.scratch = tempfile.TemporaryDirectory()
        self.addCleanup(self.scratch.cleanup)
        self.project = Path(self.scratch.name)
        where = self.project / 'work' / 'labels'
        where.mkdir(parents=True)
        (where / 'Label_Docs.py').write_text(
            'from modules.knowledge.label.primitive.declared_label import DeclaredLabel\n'
            'from modules.knowledge.content.labels.Topic import Label_Topic\n\n'
            'class Label_Docs(DeclaredLabel):\n'
            "    title = 'docs'\n"
            f'    id = {new_id()!r}\n'
            '    labels = (Label_Topic,)\n', encoding='utf-8')
        self.held = plan_registry.read(self.project)

    def refused(self, call, *args) -> str:
        with self.assertRaises(SystemExit) as raised:
            call(*args)
        return str(raised.exception.code)

    def test_an_act_label_is_not_a_task_plan_label(self) -> None:
        text = self.refused(plan_label.checked_label, ' Design ', self.held, self.project)
        self.assertIn('KIND=WORD', text)

    def test_an_act_a_plan_does_not_carry_is_refused_with_the_policys_words(self) -> None:
        text = self.refused(plan_label.checked_label, 'answer', self.held, self.project)
        self.assertIn('Topic', text)

    def test_a_word_no_act_has_is_refused_with_the_words_a_plan_may_take(self) -> None:
        self.assertIn('KIND=WORD', self.refused(plan_label.checked_label, 'gardening', self.held, self.project))

    def test_a_declared_topic_is_its_label(self) -> None:
        self.assertEqual(plan_label.checked_label('Topic=Docs', self.held, self.project).title, 'docs')

    def test_a_topic_declared_nowhere_is_refused_with_the_files_and_the_words_near_it(self) -> None:
        text = self.refused(plan_label.checked_label, 'Topic=doks', self.held, self.project)
        self.assertIn('declared by no module', text)
        self.assertIn(str(Path('work', 'labels', 'Label_Docs.py')), text)
        self.assertIn('near it: docs', text)

    def test_a_text_without_a_project_is_checked_against_topic_only(self) -> None:
        self.assertIn('KIND=WORD', self.refused(plan_label.checked_label, 'colour', plan_registry.read(None), None))
        self.assertIn('KIND=WORD', self.refused(plan_label.checked_label, 'design', plan_registry.read(None), None))

if __name__ == '__main__':
    unittest.main(verbosity=2)
