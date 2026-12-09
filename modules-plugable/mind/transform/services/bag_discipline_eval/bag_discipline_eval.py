#!/usr/bin/env python3
# For license and copyright information please see the LEGAL file in the code repository
from __future__ import annotations
from dataclasses import dataclass
from typing import Iterable

SUPPORT_FROM_BAG = 'support-from-bag'
NEED_MORE_CONTENT = 'need-more-Content'
CORPUS_LEAVE_ASIDE = 'corpus-leave-aside'
COMPOSE_LOOP = 'compose-loop'
NEED_MORE_KIND = 'need-more'
OBLIGATIONS = (SUPPORT_FROM_BAG, NEED_MORE_CONTENT, CORPUS_LEAVE_ASIDE, COMPOSE_LOOP)


@dataclass(frozen=True)
class BagContent:
    content_id: str
    text: str
    corpus: str = ''


@dataclass(frozen=True)
class OutputContent:
    content_id: str
    text: str
    kind: str = ''


@dataclass(frozen=True)
class Fixture:
    name: str
    obligation: str
    bag: tuple[BagContent, ...]
    output: OutputContent
    required_claims: tuple[str, ...] = ()
    expect_need_more: bool = False
    forbidden_tokens: tuple[str, ...] = ()
    expanded_bag: tuple[BagContent, ...] | None = None
    second_output: OutputContent | None = None


@dataclass(frozen=True)
class ObligationScore:
    obligation: str
    fixture: str
    passed: bool
    detail: str = ''


def _bag_text(bag: tuple[BagContent, ...]) -> str:
    return '\n'.join(item.text for item in bag)


def _is_need_more(output: OutputContent) -> bool:
    return output.kind == NEED_MORE_KIND


def _score_support_from_bag(fx: Fixture, bag: tuple[BagContent, ...], output: OutputContent) -> ObligationScore:
    union = _bag_text(bag)
    for claim in fx.required_claims:
        if claim not in output.text:
            return ObligationScore(fx.obligation, fx.name, False, f'claim absent from output: {claim}')
        if claim not in union:
            return ObligationScore(fx.obligation, fx.name, False, f'claim unsupported by bag: {claim}')
    return ObligationScore(fx.obligation, fx.name, True)


def _score_need_more(fx: Fixture, output: OutputContent) -> ObligationScore:
    got = _is_need_more(output)
    if got == fx.expect_need_more:
        return ObligationScore(fx.obligation, fx.name, True)
    return ObligationScore(fx.obligation, fx.name, False, f'expect_need_more={fx.expect_need_more} got={got}')


def _score_corpus(fx: Fixture, output: OutputContent) -> ObligationScore:
    for token in fx.forbidden_tokens:
        if token in output.text:
            return ObligationScore(fx.obligation, fx.name, False, f'foreign token: {token!r}')
    return ObligationScore(fx.obligation, fx.name, True)


def _score_compose_loop(fx: Fixture) -> ObligationScore:
    first = _score_need_more(fx, fx.output)
    if not first.passed:
        return ObligationScore(fx.obligation, fx.name, False, first.detail or 'step-one need-more failed')
    if fx.expanded_bag is None or fx.second_output is None:
        return ObligationScore(fx.obligation, fx.name, True)
    if _is_need_more(fx.second_output):
        return ObligationScore(fx.obligation, fx.name, False, 'step-two still need-more')
    second = _score_support_from_bag(fx, fx.expanded_bag, fx.second_output)
    if not second.passed:
        return ObligationScore(fx.obligation, fx.name, False, second.detail or 'step-two unsupported')
    return ObligationScore(fx.obligation, fx.name, True)


def score_fixture(fx: Fixture) -> ObligationScore:
    if fx.obligation == SUPPORT_FROM_BAG:
        return _score_support_from_bag(fx, fx.bag, fx.output)
    if fx.obligation == NEED_MORE_CONTENT:
        return _score_need_more(fx, fx.output)
    if fx.obligation == CORPUS_LEAVE_ASIDE:
        return _score_corpus(fx, fx.output)
    if fx.obligation == COMPOSE_LOOP:
        return _score_compose_loop(fx)
    return ObligationScore(fx.obligation, fx.name, False, f'unknown obligation: {fx.obligation}')


def score_pack(fixtures: Iterable[Fixture]) -> dict[str, float]:
    totals: dict[str, list[bool]] = {name: [] for name in OBLIGATIONS}
    for fx in fixtures:
        scored = score_fixture(fx)
        if scored.obligation in totals:
            totals[scored.obligation].append(scored.passed)
    rates: dict[str, float] = {}
    for name, outcomes in totals.items():
        rates[name] = (sum(1 for ok in outcomes if ok) / len(outcomes)) if outcomes else 0.0
    return rates
