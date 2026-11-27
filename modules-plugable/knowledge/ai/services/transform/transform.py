#!/usr/bin/env python3
# For license and copyright information please see the LEGAL file in the code repository
from __future__ import annotations
from dataclasses import dataclass
from importlib import import_module
from typing import Callable, Sequence
import itertools
_step = import_module('modules-plugable.management.agency.widgets.step_compose.step_compose')
NEED_MORE_KIND = _step.NEED_MORE_KIND
_prov = import_module('modules.knowledge.content.services.provenance.provenance')
for_model_produced = _prov.for_model_produced
ProvenanceAttachment = _prov.ProvenanceAttachment
EDGE_REPLY_TO = 'reply_to'
_ids = itertools.count(1)


@dataclass(frozen=True)
class BagItem:
    content_id: str
    text: str


@dataclass(frozen=True)
class ModelCallResult:
    text: str=''
    kind: str='message'
    complete: bool=True
    missing: tuple[str, ...]=()


ModelCall = Callable[[Sequence[BagItem]], ModelCallResult]


@dataclass(frozen=True)
class OutContent:
    content_id: str
    text: str
    kind: str
    provenance: ProvenanceAttachment


@dataclass(frozen=True)
class RelatingEdge:
    edge: str
    from_id: str
    to_id: str


@dataclass(frozen=True)
class TransformResult:
    contents: tuple[OutContent, ...]
    edges: tuple[RelatingEdge, ...]


def _next_id() -> str:
    return f'out:{next(_ids)}'


def transform(
    bag: Sequence[BagItem],
    *,
    family: str,
    model_version: str,
    adaptor: str,
    complete: bool=True,
    missing: Sequence[str]=(),
    answers: Sequence[tuple[str, str, str]]=(),
    call: ModelCall | None=None,
) -> TransformResult:
    bag_ids = tuple(item.content_id for item in bag)
    provenance = for_model_produced(
        family=family,
        model_version=model_version,
        bag_content_ids=bag_ids,
        adaptor=adaptor,
    )
    if call is not None:
        answered = call(bag)
        if not answered.complete:
            lines = [f'Need: {item}' for item in answered.missing] or ['Need: more Content']
            out = OutContent(_next_id(), '\n'.join(lines) + '\n', NEED_MORE_KIND, provenance)
            edges = (RelatingEdge(EDGE_REPLY_TO, out.content_id, bag[0].content_id),) if bag else ()
            return TransformResult((out,), edges)
        out = OutContent(_next_id(), answered.text, answered.kind, provenance)
        edges = (RelatingEdge(EDGE_REPLY_TO, out.content_id, bag[0].content_id),) if bag else ()
        return TransformResult((out,), edges)
    if not complete:
        lines = [f'Need: {item}' for item in missing] or ['Need: more Content']
        out = OutContent(_next_id(), '\n'.join(lines) + '\n', NEED_MORE_KIND, provenance)
        edges = (RelatingEdge(EDGE_REPLY_TO, out.content_id, bag[0].content_id),) if bag else ()
        return TransformResult((out,), edges)
    if answers:
        contents: list[OutContent] = []
        edges: list[RelatingEdge] = []
        for ask_id, text, kind in answers:
            out = OutContent(_next_id(), text, kind, provenance)
            contents.append(out)
            edges.append(RelatingEdge(EDGE_REPLY_TO, out.content_id, ask_id))
        return TransformResult(tuple(contents), tuple(edges))
    answer = bag[-1].text if bag else ''
    out = OutContent(_next_id(), answer, 'message', provenance)
    edges = (RelatingEdge(EDGE_REPLY_TO, out.content_id, bag[0].content_id),) if bag else ()
    return TransformResult((out,), edges)
