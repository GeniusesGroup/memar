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
_step = import_module('modules-plugable.management.agency.widgets.step_compose.step_compose')
_loop = import_module('modules-plugable.management.agency.widgets.transform_loop.transform_loop')
_ai = import_module('modules-plugable.knowledge.ai.services.transform.transform')
BagMember = _step.BagMember
ROLE_PLAN = _step.ROLE_PLAN
ROLE_REF = _step.ROLE_REF
compose_step = _step.compose_step
run_loop = _loop.run_loop
NEED_MORE = _step.NEED_MORE_KIND
ModelCallResult = _ai.ModelCallResult


class TransformLoop(unittest.TestCase):

    def test_complete_first_pass_does_not_expand(self) -> None:
        bag = compose_step(
            plan=BagMember('p1', '# Plan\nWhat is the count?', ROLE_PLAN),
            refs=(BagMember('c1', 'The count is 3.', ROLE_REF),),
        )
        result = run_loop(
            bag,
            family='acme-writer',
            model_version='1',
            adaptor='test',
            complete=True,
        )
        self.assertEqual(result.passes, 1)
        self.assertNotEqual(result.final.contents[0].kind, NEED_MORE)
        self.assertIn('3', result.final.contents[0].text)
        self.assertEqual(result.bag.content_ids(), ('p1', 'c1'))

    def test_need_more_expands_and_reinvokes(self) -> None:
        bag = compose_step(plan=BagMember('p1', '# Plan\nWhat is the count?', ROLE_PLAN))
        added = (BagMember('c1', 'The count is 3.', ROLE_REF),)

        def supply(_need):
            return added

        result = run_loop(
            bag,
            family='acme-writer',
            model_version='1',
            adaptor='test',
            complete=False,
            missing=('the count Content',),
            expand=supply,
            complete_after_expand=True,
        )
        self.assertEqual(result.passes, 2)
        self.assertNotEqual(result.final.contents[0].kind, NEED_MORE)
        self.assertEqual(result.bag.content_ids(), ('p1', 'c1'))
        self.assertIn('3', result.final.contents[0].text)

    def test_loop_passes_callable_port(self) -> None:
        bag = compose_step(plan=BagMember('p1', '# Plan\nCount?', ROLE_PLAN))
        seen: list[int] = []

        def call(items):
            seen.append(len(items))
            if len(items) == 1:
                return ModelCallResult(complete=False, missing=('count',), text='')
            return ModelCallResult(text='3\n')

        def supply(_need):
            return (BagMember('c1', 'The count is 3.', ROLE_REF),)

        result = run_loop(
            bag,
            family='acme-writer',
            model_version='1',
            adaptor='cli',
            call=call,
            expand=supply,
        )
        self.assertEqual(result.passes, 2)
        self.assertEqual(seen, [1, 2])
        self.assertEqual(result.final.contents[0].text, '3\n')


if __name__ == '__main__':
    unittest.main(verbosity=2)
