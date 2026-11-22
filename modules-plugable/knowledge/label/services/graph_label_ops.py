#!/usr/bin/env python3
# For license and copyright information please see the LEGAL file in the code repository
from __future__ import annotations
import uuid
from importlib import import_module
from typing import Callable
from modules.knowledge.label.edges.label.relation import LABEL, LABEL_OF, id_bytes
from modules.knowledge.label.primitive.label import Label, Labels
_m_graph = import_module('modules-plugable.computer.memory.store.graph.graph')
_m_store = import_module('modules.computer.memory.store.protocol.store')
_m_errors = import_module('modules-plugable.knowledge.label.services.graph_errors')
_m_graph_errors = import_module('modules-plugable.computer.memory.store.graph.errors.errors')
Graph_PutEdge = _m_graph.Graph_PutEdge
Graph_ListSidesQuery = _m_graph.Graph_ListSidesQuery
Graph_ReconcileSides = _m_graph.Graph_ReconcileSides
Graph_Error_Changed = _m_graph_errors.Graph_Error_Changed
Graph_Error_Refused = _m_graph_errors.Graph_Error_Refused
GraphLabel_Error_Changed = _m_errors.GraphLabel_Error_Changed
GraphLabel_Error_Refused = _m_errors.GraphLabel_Error_Refused
Conflict = _m_store.Conflict


def put_label(graph, thing: bytes, label: Label) -> bytes:
    result = graph.put_edge(Graph_PutEdge(graph.layout, thing, LABEL, id_bytes(label), LABEL_OF, b'', b''))
    if isinstance(result, (_m_store.Refused, _m_store.Unavailable, _m_store.Conflict)):
        raise RuntimeError(f'label edge refused: {result!r}')
    return result if isinstance(result, bytes) else result[0]


def list_label_ids(graph, thing: bytes) -> list[bytes]:
    listed = graph.list_sides(Graph_ListSidesQuery(thing, LABEL))
    if isinstance(listed, (_m_store.Refused, _m_store.Unavailable)):
        raise RuntimeError(listed)
    return [side.To for side in listed]


class _LabelsOnGraph:

    def __init__(self, graph, title_of: Callable[[str], str | None]) -> None:
        self.graph = graph
        self.title_of = title_of

    def get(self, thing: bytes) -> Labels:
        return self._labels(self._sides(thing))

    def put(self, thing: bytes, labels: Labels) -> None:
        self.edit(thing, lambda held: labels)

    def edit(self, thing: bytes, make: Callable[[Labels], Labels | None]) -> None:
        sides = self._sides(thing)
        wanted = make(self._labels(sides))
        if wanted is None:
            return
        wanted_ids = self._wanted_ids(wanted)
        participating = lambda held: [side.To for side in held if self._title(side.To) is not None]
        try:
            self.graph.reconcile_sides(Graph_ReconcileSides(thing, LABEL, LABEL_OF, tuple(wanted_ids)), participating=participating)
        except Graph_Error_Changed:
            raise GraphLabel_Error_Changed()
        except Graph_Error_Refused as err:
            raise GraphLabel_Error_Refused(err.args[0] if err.args else err)

    def _sides(self, thing: bytes) -> tuple:
        listed = self.graph.list_sides(Graph_ListSidesQuery(thing, LABEL))
        if isinstance(listed, (_m_store.Refused, _m_store.Unavailable)):
            raise GraphLabel_Error_Refused(listed)
        return tuple(listed)

    def _title(self, id_bytes: bytes) -> str | None:
        return self.title_of(str(uuid.UUID(bytes=id_bytes)))

    def _labels(self, sides: tuple) -> Labels:
        found = []
        for side in sides:
            title = self._title(side.To)
            if title is not None:
                label = Label(title, str(uuid.UUID(bytes=side.To)))
                if label not in found:
                    found.append(label)
        return Labels(tuple(found))

    def _wanted_ids(self, wanted: Labels) -> list[bytes]:
        ordered: list[bytes] = []
        for label in wanted:
            each = uuid.UUID(label.id).bytes
            if each not in ordered:
                ordered.append(each)
        return ordered


def labels_on_graph(graph, title_of: Callable[[str], str | None]) -> _LabelsOnGraph:
    return _LabelsOnGraph(graph, title_of)