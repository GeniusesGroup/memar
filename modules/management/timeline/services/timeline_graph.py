#!/usr/bin/env python3
# For license and copyright information please see the LEGAL file in the code repository
from __future__ import annotations
from modules.identity.identifier.spelling import parse
from importlib import import_module
_m_graph = import_module('modules-plugable.math.graph.graph')
_m_record = import_module('modules-plugable.computer.memory.record.record')
_m_errors = import_module('modules.management.timeline.errors.placement')
_m_types = import_module('modules.management.timeline.services.timeline_types')
_m_label_relation = import_module('modules.knowledge.label.edges.label.relation')
Graph_PutEdge = _m_graph.Graph_PutEdge
Graph_ListSidesQuery = _m_graph.Graph_ListSidesQuery
LAYOUT_COMPACT = _m_graph.LAYOUT_COMPACT
EVENT_IS = _m_types.EVENT_IS
EVENT_OF = _m_types.EVENT_OF
TASK = 'task'
fields_bytes = _m_types.fields_bytes
fields_of = _m_types.fields_of


def _as_id(value) -> bytes:
    if isinstance(value, bytes):
        return value
    return parse(str(value))


class GraphTimeline:

    def __init__(self, graph, memory, contents) -> None:
        self.graph = graph
        self.memory = memory
        self.contents = contents

    def _exists(self, timeline: bytes) -> bool:
        parts = self.memory.parts([timeline])
        if isinstance(parts, (_m_record.Refused, _m_record.Unavailable)):
            raise RuntimeError(parts)
        record = parts[0]
        if isinstance(record, (_m_record.Refused, _m_record.Unavailable)):
            raise RuntimeError(record)
        if record != _m_record.ABSENT and any(name == TASK for name, _ in record):
            return True
        for relation in (EVENT_IS, _m_label_relation.LABEL):
            listed = self.graph.list_sides(Graph_ListSidesQuery(timeline, relation))
            if isinstance(listed, (_m_graph.Refused, _m_graph.Unavailable)):
                raise RuntimeError(listed)
            if listed:
                return True
        return False

    def _sides(self, timeline: bytes) -> tuple:
        listed = self.graph.list_sides(Graph_ListSidesQuery(timeline, EVENT_IS))
        if isinstance(listed, (_m_graph.Refused, _m_graph.Unavailable)):
            raise RuntimeError(listed)
        return listed

    def _kind_of(self, content: bytes) -> str:
        kind, _, found = self.contents.read_content(content)
        return kind if found else ''

    def read_latest_placement(self, timeline, kind: str) -> tuple:
        at = _as_id(timeline)
        if not self._exists(at):
            raise _m_errors.Timeline_Error_NotFound()
        latest = (0, b'', False)
        for side in self._sides(at):
            if self._kind_of(side.To) != kind:
                continue
            held = fields_of(side.Fields)
            number = int(held['number'])
            if number >= latest[0]:
                latest = (number, side.To, True)
        return latest

    def add_placement(self, timeline, content, kind: str, placer: str, placed_at: int, after: int) -> int:
        # A later placement of the same kind does not invalidate this placement.
        del after
        at = _as_id(timeline)
        target = _as_id(content)
        if not self._exists(at):
            raise _m_errors.Timeline_Error_NotFound()
        for _ in range(128):
            sides = self._sides(at)
            next_number = max((int(fields_of(side.Fields)['number']) for side in sides), default=0) + 1
            expected = sides[0].Token if sides else _m_graph.ABSENT
            edge = Graph_PutEdge(LAYOUT_COMPACT, at, EVENT_IS, target, EVENT_OF,
                                 fields_bytes(next_number, placer, int(placed_at)), ExpectFrom=expected)
            result = self.graph.put_edge(edge)
            if isinstance(result, _m_graph.Conflict):
                continue
            if isinstance(result, (_m_graph.Refused, _m_graph.Unavailable)):
                raise RuntimeError(result)
            return next_number
        raise _m_errors.Timeline_Error_Changed()

    def list_placements(self, timeline) -> list[dict]:
        at = _as_id(timeline)
        if not self._exists(at):
            raise _m_errors.Timeline_Error_NotFound()
        found = []
        for side in self._sides(at):
            held = fields_of(side.Fields)
            found.append({
                'content': side.To,
                'kind': self._kind_of(side.To),
                'number': int(held['number']),
                'placed_at': int(held['placed_at']),
                'placer': held['placer'],
            })
        found.sort(key=lambda part: part['number'])
        return found
