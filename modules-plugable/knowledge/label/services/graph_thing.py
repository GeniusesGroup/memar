#!/usr/bin/env python3
# For license and copyright information please see the LEGAL file in the code repository
from __future__ import annotations
import uuid
from importlib import import_module
from machine.console import fail
_m_errors = import_module('modules-plugable.knowledge.label.services.graph_errors')
_m_ops = import_module('modules-plugable.knowledge.label.services.graph_label_ops')
_m_rank_errors = import_module('modules-plugable.identity.thing.priority.errors.errors')
ThingStores_Error_NoProjectPath = _m_errors.ThingStores_Error_NoProjectPath
labels_on_graph = _m_ops.labels_on_graph
REFUSED = (
    ThingStores_Error_NoProjectPath,
    _m_errors.GraphOpen_Error_NoProject,
    _m_errors.GraphOpen_Error_NotBound,
    _m_errors.GraphOpen_Error_Refused,
    _m_errors.GraphLabel_Error_Changed,
    _m_errors.GraphLabel_Error_Refused,
    _m_rank_errors.GraphRank_Error_Changed,
    _m_rank_errors.GraphRank_Error_Refused,
)


class ThingStores_Graph:

    def __init__(self, thing: bytes, labels, graph) -> None:
        self.thing = thing
        self.labels = labels
        self.graph = graph


def _uuid_bytes(text: str) -> bytes | None:
    try:
        return uuid.UUID(str(text)).bytes
    except ValueError:
        return None


def _stores_for_thing(thing: str, project, wiring):
    thing_bytes = _uuid_bytes(thing)
    if thing_bytes is None:
        fail(f'needs thing id as a UUID; {thing!r} is not one')
    if project is None:
        raise ThingStores_Error_NoProjectPath()
    graph = wiring.open_graph(project)
    title_of = wiring.title_of_project(project)
    return ThingStores_Graph(thing_bytes, labels_on_graph(graph, title_of), graph)


def graph_stores(thing, project, wiring, service_id: str):
    if not thing:
        fail(f'service {service_id} needs thing')
    try:
        return _stores_for_thing(thing, project, wiring())
    except REFUSED as refused:
        fail(str(refused))
