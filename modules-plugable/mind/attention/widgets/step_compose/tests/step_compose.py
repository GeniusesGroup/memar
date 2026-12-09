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
_m = import_module('modules-plugable.management.agency.widgets.step_compose.step_compose')
BagMember = _m.BagMember
compose_step = _m.compose_step
need_more_from = _m.need_more_from
expand_bag = _m.expand_bag
should_recompose = _m.should_recompose
ROLE_PLAN = _m.ROLE_PLAN
ROLE_RULE = _m.ROLE_RULE
ROLE_SERVICE = _m.ROLE_SERVICE
ROLE_REF = _m.ROLE_REF
NEED_MORE_KIND = _m.NEED_MORE_KIND


class ComposeStep(unittest.TestCase):

    def test_order_is_plan_rules_services_refs(self) -> None:
        bag = compose_step(
            plan=BagMember('p1', '# Plan', ROLE_PLAN),
            rules=(BagMember('r1', 'rule text', ROLE_RULE),),
            services=(BagMember('s1', 'service card', ROLE_SERVICE),),
            refs=(BagMember('x1', 'timeline ref', ROLE_REF),),
        )
        self.assertEqual([m.role for m in bag.members], [ROLE_PLAN, ROLE_RULE, ROLE_SERVICE, ROLE_REF])
        self.assertEqual(bag.content_ids(), ('p1', 'r1', 's1', 'x1'))

    def test_missing_optional_sources_are_omitted(self) -> None:
        bag = compose_step(plan=BagMember('p1', '# Plan', ROLE_PLAN))
        self.assertEqual(bag.content_ids(), ('p1',))

    def test_no_normative_dump_member_is_invented(self) -> None:
        bag = compose_step(plan=BagMember('p1', '# Plan\n## Steps\n1. Do.', ROLE_PLAN))
        self.assertFalse(any('normative' in m.role for m in bag.members))
        self.assertEqual(len(bag.members), 1)


class NeedMore(unittest.TestCase):

    def test_kind_need_more_is_recognized(self) -> None:
        need = need_more_from(NEED_MORE_KIND, 'Need: the count Content.\nNeed: the prior decision.', 'o1')
        self.assertIsNotNone(need)
        assert need is not None
        self.assertEqual(need.kind, NEED_MORE_KIND)
        self.assertEqual(need.missing, ('the count Content.', 'the prior decision.'))
        self.assertTrue(should_recompose(need))

    def test_other_kind_is_not_need_more(self) -> None:
        self.assertIsNone(need_more_from('report', 'The count is 3.', 'o2'))
        self.assertFalse(should_recompose(None))

    def test_expand_appends_new_contents_only(self) -> None:
        bag = compose_step(plan=BagMember('p1', '# Plan', ROLE_PLAN))
        expanded = expand_bag(bag, (BagMember('p1', '# Plan', ROLE_PLAN), BagMember('c2', 'The count is 3.', ROLE_REF)))
        self.assertEqual(expanded.content_ids(), ('p1', 'c2'))


if __name__ == '__main__':
    unittest.main(verbosity=2)
