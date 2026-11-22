#!/usr/bin/env python3
# For license and copyright information please see the LEGAL file in the code repository
from __future__ import annotations
import sys
import unittest
from importlib import import_module
from pathlib import Path
BUDGET_SECONDS = 20
TESTS = Path(__file__).resolve().parent
TOP = next(p for p in TESTS.parents if (p / 'modules-plugable').is_dir() and (p / 'bundles').is_dir())
sys.path.insert(0, str(TOP / 'bundles' / 'memar' / 'services'))
sys.path.insert(1, str(TOP / 'bundles' / 'memar'))
sys.path.insert(2, str(TOP))
sys.dont_write_bytecode = True
from modules.knowledge.label.primitive.declared_label import DeclaredLabel
from modules.knowledge.label.primitive.label import Label, LabelDefinition, LabelKind, LabelRegistry, Labels, new_id
from modules.knowledge.label.services.declarations import Declared
resolve_label = import_module('modules.knowledge.label.widgets.resolve-label.resolve_label')
KIND = LabelKind(Label('Topic', new_id()), 'a subject', 'a topic', str.lower)
ACT = LabelDefinition(Label('design', new_id()))
ROOT = Path('project')

class Label_Khayyam(DeclaredLabel):
    title = 'khayyam'
    id = new_id()
    labels = ()

class Label_Fresh(DeclaredLabel):
    title = 'fresh'
    id = new_id()
    labels = ()

def stub(one: str, two: str) -> int:
    row = list(range(len(two) + 1))
    for i, a in enumerate(one, 1):
        last, row[0] = row[0], i
        for j, b in enumerate(two, 1):
            last, row[j] = row[j], min(row[j] + 1, row[j - 1] + 1, last + (a != b))
    return row[-1]

def defined(declaration: type) -> LabelDefinition:
    return LabelDefinition(declaration.as_label, (KIND.label,))

class Fixture(unittest.TestCase):

    def setUp(self) -> None:
        self.found = tuple(defined(item) for item in (Label_Khayyam, Label_Fresh))
        self.registry = LabelRegistry((KIND,), self.found, (ACT,))
        self.declarations = tuple(Declared(definition, ROOT / 'work' / 'labels' / f'{definition.label.title}.py') for definition in self.found)

    def checked(self, text: str) -> Label:
        return resolve_label.checked(self.registry, text, stub, self.declarations, ROOT)

    def refused(self, text: str) -> str:
        with self.assertRaises(SystemExit) as raised:
            self.checked(text)
        return str(raised.exception.code)

class Checked(Fixture):

    def test_acceptance_may_name_a_label_or_its_kind(self) -> None:
        self.assertEqual(resolve_label.checked(self.registry, 'design', stub, accepted=Labels((ACT.label,))), ACT.label)
        self.assertEqual(resolve_label.checked(self.registry, 'Topic=khayyam', stub, accepted=Labels((KIND.label,))), Label_Khayyam.as_label)

    def test_a_declared_but_unaccepted_label_is_refused(self) -> None:
        with self.assertRaises(SystemExit) as raised:
            resolve_label.checked(self.registry, 'design', stub, accepted=Labels((KIND.label,)))
        self.assertIn('does not accept', str(raised.exception.code))
        self.assertIn('Topic', str(raised.exception.code))

    def test_empty_acceptance_refuses_every_label(self) -> None:
        with self.assertRaises(SystemExit):
            resolve_label.checked(self.registry, 'design', stub, accepted=Labels())

    def test_a_declared_word_of_a_kind_is_its_label(self) -> None:
        self.assertEqual(self.checked('Topic=Khayyam'), Label_Khayyam.as_label)

    def test_a_plain_word_is_its_label(self) -> None:
        self.assertEqual(self.checked('design'), ACT.label)

    def test_a_word_of_a_kind_declared_nowhere_is_refused_with_the_declaration_to_write(self) -> None:
        text = self.refused('Topic=Brand-New')
        self.assertIn("'brand-new'", text)
        self.assertIn('Label_BrandNew(DeclaredLabel)', text)
        self.assertIn('labels=(Label_Topic,)', text)
        self.assertNotIn('task', text)

    def test_the_refusal_names_the_files_that_declare_the_kind(self) -> None:
        text = self.refused('Topic=zzzzzzzzzzzz')
        self.assertIn(str(Path('work', 'labels', 'khayyam.py')), text)

    def test_the_refusal_names_the_declared_words_near_it(self) -> None:
        text = self.refused('Topic=khayam')
        self.assertIn('near it: khayyam', text)

    def test_a_text_that_is_no_label_is_refused_with_the_registrys_own_words(self) -> None:
        self.assertIn('KIND=WORD', self.refused('colour'))
        text = self.refused('Colour=red')
        self.assertIn('Topic', text)
        self.assertNotIn('plan', text)

class ToRemove(Fixture):

    def remove(self, text: str, carried: Labels) -> Label | None:
        return resolve_label.to_remove(self.registry, text, carried)

    def test_a_declared_word_is_the_label_to_take_out(self) -> None:
        self.assertEqual(self.remove('Topic=khayyam', Labels()), Label_Khayyam.as_label)

    def test_a_word_declared_nowhere_is_the_one_carried_under_it(self) -> None:
        carried = Label('gone', new_id())
        self.assertEqual(self.remove('Topic=Gone', Labels((carried,))), carried)

    def test_a_word_declared_nowhere_and_not_carried_is_none(self) -> None:
        self.assertIsNone(self.remove('Topic=gone', Labels()))

    def test_a_text_of_a_kind_no_plan_carries_is_refused(self) -> None:
        with self.assertRaises(SystemExit):
            self.remove('Colour=red', Labels())

if __name__ == '__main__':
    unittest.main(verbosity=2)
