#!/usr/bin/env python3
# For license and copyright information please see the LEGAL file in the code repository
from __future__ import annotations
from importlib import import_module
import ast
import re
import sys
import unittest
from pathlib import Path
BUDGET_SECONDS = 20
TESTS = Path(__file__).resolve().parent
TOP = next(p for p in TESTS.parents if (p / 'modules-plugable').is_dir() and (p / 'bundles').is_dir())
SCRIPTS = TOP / 'bundles' / 'memar'
sys.path.insert(0, str(SCRIPTS / 'services'))
sys.path.insert(1, str(SCRIPTS))
sys.path.insert(2, str(TOP))
sys.dont_write_bytecode = True
_m_acts = import_module('modules-plugable.management.task.labels.acts.acts')
Acts = _m_acts.Acts
Label_Act = import_module('modules-plugable.management.task.labels.acts.Act').Label_Act
DeclaredLabel = import_module('modules.knowledge.label.primitive.declared_label').DeclaredLabel
LABELS = TOP / 'modules-plugable/management/task/labels/acts'
DECLARATION = LABELS / 'acts.py'
RETIRED = ('ideation', 'modeling')
WHO_RUNS = re.compile(r'\b(models?|tiers?|strong|stronger|strongest|cheap|cheaper|small|smaller|claude|opus|sonnet|haiku|fable|gpt)\b', re.IGNORECASE)

class Words(unittest.TestCase):

    def test_act_catalog_is_derived_from_label_classification(self) -> None:
        self.assertEqual(Acts.all(), DeclaredLabel.having(Label_Act))

    def test_the_acts_in_their_order(self) -> None:
        self.assertEqual([kind.title for kind in Acts.all()], ['answer', 'plan', 'design', 'critique', 'implement', 'document', 'mechanical'])

    def test_each_word_is_lower_case_with_one_sentence_of_meaning(self) -> None:
        for kind in Acts.all():
            with self.subTest(kind=kind.title):
                self.assertRegex(kind.title, '^[a-z]+$')
                self.assertTrue(kind.Overview().endswith('.'))
                self.assertEqual(kind.Overview().count('. '), 0)

    def test_a_word_is_read_in_any_case_and_a_word_that_is_no_act_is_none(self) -> None:
        self.assertIs(Acts.read(' Design '), Acts.DESIGN)
        for word in ('', 'modelling', *RETIRED):
            with self.subTest(word=word):
                self.assertIsNone(Acts.read(word))

    def test_the_titles_are_the_words_of_all_the_acts(self) -> None:
        self.assertEqual(Acts.titles(), tuple(kind.title for kind in Acts.all()))

class OnlyMeaning(unittest.TestCase):

    def test_each_act_is_classified_once_by_the_act_label(self) -> None:
        self.assertEqual(tuple(kind for kind in Acts.all() if Label_Act in kind.labels), Acts.all())

    def test_an_act_holds_its_word_and_meaning_and_nothing_about_a_plan(self) -> None:
        for kind in Acts.all():
            with self.subTest(kind=kind.title):
                self.assertTrue(kind.Overview())
                self.assertEqual(kind.labels, (Label_Act,))
                for name in ('carried', 'passages', 'applies'):
                    self.assertFalse(hasattr(kind, name), name)
                self.assertNotIn('no plan', kind.Overview())
                self.assertNotIn('carries', kind.Overview())

    def test_the_declaration_names_no_document_section(self) -> None:
        tree = ast.parse(DECLARATION.read_text(encoding='utf-8'))
        cited = [node.value for node in ast.walk(tree) if isinstance(node, ast.Constant) and isinstance(node.value, str) and re.search(r'\.md#', node.value)]
        self.assertEqual(cited, [])

    def test_the_ids_are_not_shared_by_two_acts(self) -> None:
        ids = [kind.id for kind in Acts.all() if kind.id]
        self.assertEqual(len(ids), len(set(ids)))

class NothingAboutWho(unittest.TestCase):

    def test_the_declarations_name_no_ai_and_no_class_of_ai(self) -> None:
        found = sorted({match.group(0).lower() for path in LABELS.glob('*.py') for match in WHO_RUNS.finditer(path.read_text(encoding='utf-8'))})
        self.assertEqual(found, [])

    def test_the_check_would_see_such_a_word(self) -> None:
        self.assertTrue(WHO_RUNS.search('runs on the strongest model'))

def sources() -> list[Path]:
    skipped = {path.resolve() for path in LABELS.glob('*.py')}
    found = [path for path in sorted(SCRIPTS.rglob('*.py')) if 'tests' not in path.relative_to(SCRIPTS).parts[:-1] and path.resolve() not in skipped]
    for module in ('modules/knowledge/content', 'modules/process', 'modules/computer/module', 'modules-plugable/knowledge/documentation/plan', 'modules/knowledge/label', 'modules/management/task', 'modules-plugable/management/task', 'modules/mind/transform', 'modules-plugable/mind/transform', 'bundles/memar'):
        found.extend((path for path in sorted((TOP / module).rglob('*.py')) if 'tests' not in path.relative_to(TOP).parts and '__pycache__' not in path.parts and (path.resolve() not in skipped)))
    return found

class WrittenOnce(unittest.TestCase):

    def test_no_other_source_spells_an_act_word_as_a_string_of_its_own(self) -> None:
        words = {*Acts.titles(), *RETIRED} - {Acts.PLAN.title, Acts.DOCUMENT.title}
        spelt = []
        for path in sources():
            tree = ast.parse(path.read_text(encoding='utf-8'), filename=str(path))
            for node in ast.walk(tree):
                if isinstance(node, ast.Constant) and isinstance(node.value, str) and (node.value.strip().lower() in words):
                    spelt.append(f'{path.relative_to(TOP).as_posix()}:{node.lineno} {node.value!r}')
        self.assertEqual(spelt, [])

    def test_the_scan_reads_the_shelves(self) -> None:
        names = {path.relative_to(TOP).as_posix() for path in sources()}
        self.assertIn('modules-plugable/management/task/services/ensure.py', names)
        self.assertIn('modules-plugable/mind/attention/widgets/context_index/context_index.py', names)
        self.assertNotIn('modules-plugable/management/task/labels/acts/acts.py', names)

class Homes(unittest.TestCase):

    def test_no_label_named_for_a_kind_of_task_is_declared(self) -> None:
        declared = [path.name for path in (TOP / 'modules/management/task/labels').glob('*.py')]
        self.assertNotIn('TaskKind.py', declared)

    def test_the_acts_are_declared_in_the_agency_domain_alone(self) -> None:
        names = {path.name for path in (TOP / 'modules/management/task/labels').glob('*.py')}
        self.assertFalse(names & {f'{kind.__name__.removeprefix("Label_")}.py' for kind in Acts.all()})
        self.assertFalse((TOP / 'modules/management/task/labels/acts.py').exists())
if __name__ == '__main__':
    unittest.main(verbosity=2)
