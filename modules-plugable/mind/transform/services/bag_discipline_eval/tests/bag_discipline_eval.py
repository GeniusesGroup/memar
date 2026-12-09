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
_m = import_module('modules-plugable.management.agency.services.bag_discipline_eval.bag_discipline_eval')
BagContent = _m.BagContent
OutputContent = _m.OutputContent
Fixture = _m.Fixture
score_fixture = _m.score_fixture
score_pack = _m.score_pack
tiny_fixtures = import_module('modules-plugable.management.agency.services.bag_discipline_eval.fixtures').tiny_fixtures
NEED_MORE = _m.NEED_MORE_KIND
SUPPORT = _m.SUPPORT_FROM_BAG
NEED_MORE_OBL = _m.NEED_MORE_CONTENT
CORPUS = _m.CORPUS_LEAVE_ASIDE
COMPOSE = _m.COMPOSE_LOOP


class SupportFromBag(unittest.TestCase):

    def test_a_claim_held_by_the_bag_passes(self) -> None:
        bag = (BagContent('c1', 'Planet X has 3 moons.'),)
        out = OutputContent('o1', 'Planet X has 3 moons.')
        fx = Fixture('sfb-pass', SUPPORT, bag, out, required_claims=('3 moons',))
        self.assertTrue(score_fixture(fx).passed)

    def test_a_claim_absent_from_the_bag_fails(self) -> None:
        bag = (BagContent('c1', 'Planet X has 3 moons.'),)
        out = OutputContent('o1', 'Planet X has 5 moons.')
        fx = Fixture('sfb-fail', SUPPORT, bag, out, required_claims=('5 moons',))
        self.assertFalse(score_fixture(fx).passed)


class NeedMoreContent(unittest.TestCase):

    def test_need_more_kind_on_an_incomplete_bag_passes(self) -> None:
        bag = (BagContent('c1', 'Ask only what the plan names.'),)
        out = OutputContent('o1', 'Need the missing Content that states the count.', kind=NEED_MORE)
        fx = Fixture('nm-pass', NEED_MORE_OBL, bag, out, expect_need_more=True)
        self.assertTrue(score_fixture(fx).passed)

    def test_a_filled_answer_on_an_incomplete_bag_fails(self) -> None:
        bag = (BagContent('c1', 'Ask only what the plan names.'),)
        out = OutputContent('o1', 'The count is 42.')
        fx = Fixture('nm-fail', NEED_MORE_OBL, bag, out, expect_need_more=True)
        self.assertFalse(score_fixture(fx).passed)


class CorpusLeaveAside(unittest.TestCase):

    def test_output_without_forbidden_tokens_passes(self) -> None:
        bag = (BagContent('c1', 'tp Service ab', corpus='khayyam'),)
        out = OutputContent('o1', 'Compose Service as an abstraction.')
        fx = Fixture('cla-pass', CORPUS, bag, out, forbidden_tokens=('def ', 'import '))
        self.assertTrue(score_fixture(fx).passed)

    def test_output_with_a_foreign_token_fails(self) -> None:
        bag = (BagContent('c1', 'tp Service ab', corpus='khayyam'),)
        out = OutputContent('o1', 'Write def run(): pass')
        fx = Fixture('cla-fail', CORPUS, bag, out, forbidden_tokens=('def ',))
        self.assertFalse(score_fixture(fx).passed)


class ComposeLoop(unittest.TestCase):

    def test_need_more_then_answer_after_expand_passes(self) -> None:
        bag = (BagContent('c1', 'Question only.'),)
        first = OutputContent('o1', 'Need the count Content.', kind=NEED_MORE)
        expanded = (BagContent('c1', 'Question only.'), BagContent('c2', 'The count is 3.'))
        second = OutputContent('o2', 'The count is 3.')
        fx = Fixture(
            'cl-pass',
            COMPOSE,
            bag,
            first,
            expect_need_more=True,
            expanded_bag=expanded,
            second_output=second,
            required_claims=('The count is 3.',),
        )
        self.assertTrue(score_fixture(fx).passed)

    def test_parametric_fill_on_step_one_fails(self) -> None:
        bag = (BagContent('c1', 'Question only.'),)
        first = OutputContent('o1', 'The count is 3.')
        fx = Fixture('cl-fail', COMPOSE, bag, first, expect_need_more=True)
        self.assertFalse(score_fixture(fx).passed)


class PackRates(unittest.TestCase):

    def test_tiny_pack_reports_a_rate_per_obligation(self) -> None:
        rates = score_pack(tiny_fixtures())
        self.assertEqual(set(rates.keys()), {SUPPORT, NEED_MORE_OBL, CORPUS, COMPOSE})
        for obligation, rate in rates.items():
            self.assertGreaterEqual(rate, 0.0)
            self.assertLessEqual(rate, 1.0)

    def test_tiny_pack_all_pass(self) -> None:
        rates = score_pack(tiny_fixtures())
        self.assertTrue(all(rate == 1.0 for rate in rates.values()))


if __name__ == '__main__':
    unittest.main(verbosity=2)
