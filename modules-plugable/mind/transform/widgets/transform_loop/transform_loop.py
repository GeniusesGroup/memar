#!/usr/bin/env python3
# For license and copyright information please see the LEGAL file in the code repository
"""Agency loop: step bag → AI.transform → expand on need-more → re-invoke.

AI stays stateless; this widget owns the loop. See
`rules/compose-invokes-transform-then-need-more/`.
"""
from __future__ import annotations
from dataclasses import dataclass
from importlib import import_module
from typing import Callable, Sequence
_step = import_module('modules-plugable.management.agency.widgets.step_compose.step_compose')
BagMember = _step.BagMember
NeedMore = _step.NeedMore
StepBag = _step.StepBag
expand_bag = _step.expand_bag
need_more_from = _step.need_more_from
_ai = import_module('modules-plugable.mind.transform.services.transform.transform')
BagItem = _ai.BagItem
ModelCall = _ai.ModelCall
TransformResult = _ai.TransformResult
transform = _ai.transform

Expand = Callable[[NeedMore], Sequence[BagMember]]


@dataclass(frozen=True)
class LoopResult:
    final: TransformResult
    bag: StepBag
    passes: int


def _as_items(bag: StepBag) -> tuple[BagItem, ...]:
    return tuple(BagItem(member.content_id, member.text) for member in bag.members)


def run_loop(
    bag: StepBag,
    *,
    family: str,
    model_version: str,
    adaptor: str,
    complete: bool=True,
    missing: Sequence[str]=(),
    expand: Expand | None=None,
    complete_after_expand: bool=True,
    max_passes: int=4,
    call: ModelCall | None=None,
) -> LoopResult:
    current = bag
    passes = 0
    want_complete = complete
    want_missing: Sequence[str] = missing
    last: TransformResult | None = None
    while passes < max_passes:
        passes += 1
        last = transform(
            _as_items(current),
            family=family,
            model_version=model_version,
            adaptor=adaptor,
            complete=want_complete,
            missing=want_missing,
            call=call,
        )
        out = last.contents[0]
        need = need_more_from(out.kind, out.text, out.content_id)
        if need is None or expand is None:
            return LoopResult(last, current, passes)
        added = tuple(expand(need))
        if not added:
            return LoopResult(last, current, passes)
        current = expand_bag(current, added)
        want_complete = complete_after_expand
        want_missing = ()
    assert last is not None
    return LoopResult(last, current, passes)
