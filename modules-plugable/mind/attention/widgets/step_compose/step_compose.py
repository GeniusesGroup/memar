#!/usr/bin/env python3
# For license and copyright information please see the LEGAL file in the code repository
from __future__ import annotations
from dataclasses import dataclass
from typing import Sequence

ROLE_PLAN = 'plan'
ROLE_RULE = 'rule'
ROLE_SERVICE = 'service'
ROLE_REF = 'ref'
NEED_MORE_KIND = 'need-more'
_NEED_LINE = 'Need:'


@dataclass(frozen=True)
class BagMember:
    content_id: str
    text: str
    role: str


@dataclass(frozen=True)
class StepBag:
    members: tuple[BagMember, ...]

    def content_ids(self) -> tuple[str, ...]:
        return tuple(member.content_id for member in self.members)


@dataclass(frozen=True)
class NeedMore:
    content_id: str
    missing: tuple[str, ...]
    kind: str = NEED_MORE_KIND
    text: str = ''


def compose_step(
    *,
    plan: BagMember,
    rules: Sequence[BagMember]=(),
    services: Sequence[BagMember]=(),
    refs: Sequence[BagMember]=(),
) -> StepBag:
    if plan.role != ROLE_PLAN:
        raise ValueError('plan')
    members: list[BagMember] = [plan]
    for group, expected in ((rules, ROLE_RULE), (services, ROLE_SERVICE), (refs, ROLE_REF)):
        for member in group:
            if member.role != expected:
                raise ValueError(expected)
            members.append(member)
    return StepBag(tuple(members))


def _missing_from(text: str) -> tuple[str, ...]:
    found: list[str] = []
    for line in text.splitlines():
        stripped = line.strip()
        if stripped.startswith(_NEED_LINE):
            found.append(stripped[len(_NEED_LINE):].strip())
    return tuple(found)


def need_more_from(kind: str, text: str, content_id: str='') -> NeedMore | None:
    if kind != NEED_MORE_KIND:
        return None
    return NeedMore(content_id=content_id, missing=_missing_from(text), kind=NEED_MORE_KIND, text=text)


def should_recompose(need: NeedMore | None) -> bool:
    return need is not None


def expand_bag(bag: StepBag, added: Sequence[BagMember]) -> StepBag:
    seen = set(bag.content_ids())
    members = list(bag.members)
    for member in added:
        if member.content_id in seen:
            continue
        seen.add(member.content_id)
        members.append(member)
    return StepBag(tuple(members))
