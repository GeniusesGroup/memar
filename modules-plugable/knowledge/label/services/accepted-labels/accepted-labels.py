#!/usr/bin/env python3
# For license and copyright information please see the LEGAL file in the code repository
from __future__ import annotations
from importlib import import_module

_relation = import_module('modules.knowledge.label.edges.label-allowed.relation')
_graph = import_module('modules-plugable.math.graph.graph')
_errors = import_module('modules-plugable.knowledge.label.services.graph_errors')
_type_is = import_module('modules.math.type.services.put-type-is.put_type_is')
LABEL_ALLOWED_IN = _relation.LABEL_ALLOWED_IN
ALLOWED_LABEL_IS = _relation.ALLOWED_LABEL_IS
TYPE_IS = _type_is.TYPE_IS


def read(graph, subject: bytes) -> tuple[bytes, ...]:
    found: list[bytes] = []

    def add_for(identifier: bytes) -> None:
        answer = graph.list_sides(_graph.Graph_ListSidesQuery(identifier, ALLOWED_LABEL_IS))
        if isinstance(answer, (_graph.Refused, _graph.Unavailable)):
            raise _errors.GraphLabel_Error_Refused(answer)
        for side in answer:
            if side.To not in found:
                found.append(side.To)

    add_for(subject)
    typed = graph.list_sides(_graph.Graph_ListSidesQuery(subject, TYPE_IS))
    if isinstance(typed, (_graph.Refused, _graph.Unavailable)):
        raise _errors.GraphLabel_Error_Refused(typed)
    for side in typed:
        add_for(side.To)
    return tuple(found)
