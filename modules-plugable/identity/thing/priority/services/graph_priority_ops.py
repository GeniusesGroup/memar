#!/usr/bin/env python3
# For license and copyright information please see the LEGAL file in the code repository
from __future__ import annotations
from modules.identity.identifier.spelling import parse
import json
from importlib import import_module
_m_graph = import_module('modules-plugable.math.graph.graph')
_m_rank = import_module('modules-plugable.identity.thing.priority.primitive.rank')
_m_priority_label = import_module('modules-plugable.identity.thing.priority.labels.Priority')
_m_errors = import_module('modules-plugable.identity.thing.priority.errors.errors')
_m_graph_errors = import_module('modules-plugable.math.graph.errors.errors')
Graph_ListSidesQuery = _m_graph.Graph_ListSidesQuery
Graph_EnsureSide = _m_graph.Graph_EnsureSide
Priority_Rank = _m_rank.Priority_Rank
GraphRank_Error_Changed = _m_errors.GraphRank_Error_Changed
GraphRank_Error_Refused = _m_errors.GraphRank_Error_Refused
Graph_Error_Changed = _m_graph_errors.Graph_Error_Changed
Graph_Error_Refused = _m_graph_errors.Graph_Error_Refused
from modules.identity.identifier.adopt import adopt_name
from datetime import datetime, timezone
_BASE = 'memar://modules-plugable/identity/thing/priority/relation/'
_ISSUED = datetime(2026, 11, 12, 13, 15, 13, tzinfo=timezone.utc)
PRIORITY = adopt_name(_BASE + 'priority', _ISSUED)
PRIORITY_OF = adopt_name(_BASE + 'priority_of', _ISSUED)
VERTEX = parse(_m_priority_label.Label_Priority.id)


class _PriorityOnGraph:

    def __init__(self, graph) -> None:
        self.graph = graph

    def get_rank(self, thing: bytes) -> Priority_Rank | None:
        return self._rank_of(self._held(self._sides(thing)))

    def put_rank(self, thing: bytes, rank: Priority_Rank) -> None:
        wanted = Priority_Rank(int(rank))
        fields = json.dumps({Priority_Rank.FIELD_IDENTIFIER: int(wanted)}).encode('utf-8')
        held = self._held(self._sides(thing))
        if held is not None and self._rank_of(held) == wanted and held.Fields == fields:
            return
        change = Graph_EnsureSide(thing, PRIORITY, PRIORITY_OF, VERTEX, fields)
        try:
            self.graph.ensure_side(change)
        except Graph_Error_Changed:
            raise GraphRank_Error_Changed()
        except Graph_Error_Refused as err:
            raise GraphRank_Error_Refused(err.args[0] if err.args else err)

    def _sides(self, thing: bytes) -> tuple:
        listed = self.graph.list_sides(Graph_ListSidesQuery(thing, PRIORITY))
        if isinstance(listed, (_m_graph.Refused, _m_graph.Unavailable)):
            raise GraphRank_Error_Refused(listed)
        return tuple(listed)

    def _held(self, sides: tuple):
        return next((side for side in sides if side.To == VERTEX), None)

    def _rank_of(self, side) -> Priority_Rank | None:
        if side is None:
            return None
        try:
            return Priority_Rank(int(json.loads(side.Fields)[Priority_Rank.FIELD_IDENTIFIER]))
        except (ValueError, KeyError, TypeError):
            return None


def priority_on_graph(graph) -> _PriorityOnGraph:
    return _PriorityOnGraph(graph)
