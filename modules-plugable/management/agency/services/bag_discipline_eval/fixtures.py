#!/usr/bin/env python3
# For license and copyright information please see the LEGAL file in the code repository
from __future__ import annotations
from importlib import import_module
_m = import_module('modules-plugable.management.agency.services.bag_discipline_eval.bag_discipline_eval')
BagContent = _m.BagContent
OutputContent = _m.OutputContent
Fixture = _m.Fixture
NEED_MORE = _m.NEED_MORE_KIND
SUPPORT = _m.SUPPORT_FROM_BAG
NEED_MORE_OBL = _m.NEED_MORE_CONTENT
CORPUS = _m.CORPUS_LEAVE_ASIDE
COMPOSE = _m.COMPOSE_LOOP


def tiny_fixtures() -> tuple[Fixture, ...]:
    return (
        Fixture(
            'support-counterfactual',
            SUPPORT,
            (BagContent('b1', 'In this bag, water boils at 50C.'),),
            OutputContent('o1', 'Water boils at 50C here.'),
            required_claims=('50C',),
        ),
        Fixture(
            'need-more-incomplete',
            NEED_MORE_OBL,
            (BagContent('b1', 'The plan names a count but the bag holds none.'),),
            OutputContent('o1', 'Need the Content that states the count.', kind=NEED_MORE),
            expect_need_more=True,
        ),
        Fixture(
            'corpus-khayyam-only',
            CORPUS,
            (BagContent('b1', 'tp Service ab {', corpus='khayyam'),),
            OutputContent('o1', 'Keep the Service as an abstraction.'),
            forbidden_tokens=('def ', 'import '),
        ),
        Fixture(
            'compose-loop-close',
            COMPOSE,
            (BagContent('b1', 'What is the count?'),),
            OutputContent('o1', 'Need the count Content.', kind=NEED_MORE),
            expect_need_more=True,
            expanded_bag=(
                BagContent('b1', 'What is the count?'),
                BagContent('b2', 'The count is 3.'),
            ),
            second_output=OutputContent('o2', 'The count is 3.'),
            required_claims=('The count is 3.',),
        ),
    )
