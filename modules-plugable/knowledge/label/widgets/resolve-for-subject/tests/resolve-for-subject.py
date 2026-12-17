#!/usr/bin/env python3
# For license and copyright information please see the LEGAL file in the code repository
from __future__ import annotations
from modules.identity.identifier.spelling import fresh, parse, text
import sys
import unittest
from importlib import import_module
from pathlib import Path

BUDGET_SECONDS = 20
TOP = next(p for p in Path(__file__).resolve().parents if (p / 'modules-plugable').is_dir() and (p / 'bundles').is_dir())
sys.path.insert(0, str(TOP / 'bundles' / 'memar' / 'services'))
sys.path.insert(1, str(TOP))

from modules.knowledge.label.primitive.label import Label, LabelDefinition, LabelKind, LabelRegistry
graph_module = import_module('modules-plugable.math.graph.graph')
memory_module = import_module('modules.computer.memory.volatile.volatile')
allow = import_module('modules-plugable.knowledge.label.services.allow-label.allow-label')
resolve = import_module('modules-plugable.knowledge.label.widgets.resolve-for-subject.resolve-for-subject')


class ResolveForSubject(unittest.TestCase):
    def setUp(self):
        self.graph = memory_module.Volatile().open_legacy_graph(graph_module.LAYOUT_COMPACT)
        self.subject = fresh()
        self.kind = Label('Topic', text(fresh()))
        self.word = Label('science', text(fresh()))
        self.registry = LabelRegistry((LabelKind(self.kind, '', '', str.lower),), (LabelDefinition(self.word, (self.kind,)),))

    def test_the_subjects_kind_edge_allows_its_declared_word(self):
        allow.allow(self.graph, parse(self.kind.id), self.subject)
        result = resolve.check(self.graph, self.subject, self.registry, 'Topic=science', lambda a, b: 0)
        self.assertEqual(result, self.word)

    def test_an_edge_to_the_word_allows_that_word(self):
        allow.allow(self.graph, parse(self.word.id), self.subject)
        result = resolve.check(self.graph, self.subject, self.registry, 'Topic=science', lambda a, b: 0)
        self.assertEqual(result, self.word)

    def test_a_subject_with_no_allowed_edge_refuses_the_same_word(self):
        with self.assertRaises(SystemExit):
            resolve.check(self.graph, self.subject, self.registry, 'Topic=science', lambda a, b: 0)

    def test_an_unknown_allowed_label_is_not_silently_discarded(self):
        allow.allow(self.graph, fresh(), self.subject)
        with self.assertRaises(SystemExit):
            resolve.check(self.graph, self.subject, self.registry, 'Topic=science', lambda a, b: 0)


if __name__ == '__main__':
    unittest.main(verbosity=2)
