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
from modules.knowledge.content.primitive import topic
plan_front = import_module('modules-plugable.knowledge.documentation.plan.services.plan-front.plan_front')

class Kinds(unittest.TestCase):

    def test_a_plan_carries_the_topic_kind(self) -> None:
        self.assertEqual(plan_front.KINDS, (topic.LABEL_KIND,))
        self.assertEqual(plan_front.TOPIC, topic.LABEL_KIND_NAME)

    def test_the_kinds_are_listed_in_one_line(self) -> None:
        self.assertEqual(plan_front.kinds_listing(), topic.LABEL_KIND_NAME)

class Readers(unittest.TestCase):

    def test_the_project_is_the_one_front_matter_names(self) -> None:
        self.assertEqual(plan_front.project_of({'project': ' /work/p '}), Path('/work/p'))
        self.assertIsNone(plan_front.project_of({}))
        self.assertIsNone(plan_front.project_of(None))

    def test_the_registry_is_built_by_the_function_given_for_the_project_named(self) -> None:
        seen = []
        held = registry()
        def build(project):
            seen.append(project)
            return held
        self.assertIs(plan_front.registry_of({'project': '/work/p'}, build), held)
        self.assertIs(plan_front.registry_of(None, build), held)
        self.assertEqual(seen, [Path('/work/p'), None])

    def test_plan_front_reader_has_no_act_label_fallback(self) -> None:
        self.assertFalse(hasattr(plan_front, 'act_of'))
if __name__ == '__main__':
    unittest.main(verbosity=2)
