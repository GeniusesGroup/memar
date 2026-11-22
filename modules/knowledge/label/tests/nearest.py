#!/usr/bin/env python3
# For license and copyright information please see the LEGAL file in the code repository
from __future__ import annotations
import sys
import unittest
from importlib import import_module
from pathlib import Path
BUDGET_SECONDS = 10
TESTS = Path(__file__).resolve().parent
TOP = next(p for p in TESTS.parents if (p / 'modules-plugable').is_dir() and (p / 'bundles').is_dir())
sys.path.insert(0, str(TOP / 'bundles' / 'memar' / 'services'))
sys.path.insert(1, str(TOP / 'bundles' / 'memar'))
sys.path.insert(2, str(TOP))
sys.dont_write_bytecode = True
from modules.knowledge.label.primitive.declared_label import DeclaredLabel
from modules.knowledge.label.primitive.label import Label, LabelDefinition, LabelKind, LabelRegistry, Labels, new_id
nearest = import_module('modules.knowledge.label.services.nearest-labels.nearest_labels').nearest
KIND = LabelKind(Label('Topic', new_id()), 'a subject', 'a topic', str.lower)
OTHER = LabelKind(Label('Colour', new_id()), 'a colour', 'a colour', str.lower)

def stub(one: str, two: str) -> int:
    return abs(len(one) - len(two)) + sum(a != b for a, b in zip(one, two))

def word(title: str, kind: LabelKind=KIND) -> LabelDefinition:
    return LabelDefinition(Label(title, new_id()), (kind.label,))


class Nearest(unittest.TestCase):

    def registry(self, *definitions: LabelDefinition) -> LabelRegistry:
        return LabelRegistry((KIND, OTHER), definitions)

    def titles(self, found: Labels) -> list[str]:
        return [label.title for label in found]

    def test_the_words_of_the_kind_within_the_edits_come_back_in_alphabetical_order(self) -> None:
        registry = self.registry(word('khayyam'), word('khayyams'), word('docs'))
        self.assertEqual(self.titles(nearest(registry, 'Topic', 'khayyam', stub)), ['khayyam', 'khayyams'])

    def test_a_word_of_another_kind_is_not_near(self) -> None:
        registry = self.registry(word('khayyam', OTHER))
        self.assertEqual(self.titles(nearest(registry, 'Topic', 'khayyam', stub)), [])

    def test_the_distance_is_the_one_given(self) -> None:
        registry = self.registry(word('abc'))
        self.assertEqual(self.titles(nearest(registry, 'Topic', 'zzz', lambda one, two: 0)), ['abc'])
        self.assertEqual(self.titles(nearest(registry, 'Topic', 'abc', lambda one, two: 9)), [])

    def test_the_edits_allowed_are_a_parameter(self) -> None:
        registry = self.registry(word('abcdef'))
        self.assertEqual(self.titles(nearest(registry, 'Topic', 'abc', stub)), [])
        self.assertEqual(self.titles(nearest(registry, 'Topic', 'abc', stub, edits=3)), ['abcdef'])

    def test_a_label_whose_declaration_ended_is_left_out(self) -> None:
        ended = new_id()
        type('Label_Gone', (DeclaredLabel,), {'title': 'gone', 'id': ended, 'ExpiryDate': classmethod(lambda cls: '2026-01-01')})
        registry = self.registry(LabelDefinition(Label('gone', ended), (KIND.label,)), word('gong'))
        self.assertEqual(self.titles(nearest(registry, 'Topic', 'gonk', stub)), ['gong'])
if __name__ == '__main__':
    unittest.main(verbosity=2)
