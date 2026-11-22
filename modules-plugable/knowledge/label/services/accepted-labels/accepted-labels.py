#!/usr/bin/env python3
# For license and copyright information please see the LEGAL file in the code repository
from __future__ import annotations
from importlib import import_module

_relation = import_module('modules.knowledge.label.edges.label-allowed.relation')
_graph = import_module('modules-plugable.computer.memory.store.graph.graph')
_store = import_module('modules.computer.memory.store.protocol.store')
_errors = import_module('modules-plugable.knowledge.label.services.graph_errors')
LABEL_ALLOWED_IN = _relation.LABEL_ALLOWED_IN
ALLOWED_LABEL_IS = _relation.ALLOWED_LABEL_IS


def read(graph, subject: bytes) -> tuple[bytes, ...]:
    answer = graph.list_sides(_graph.Graph_ListSidesQuery(subject, ALLOWED_LABEL_IS))
    if isinstance(answer, (_store.Refused, _store.Unavailable)):
        raise _errors.GraphLabel_Error_Refused(answer)
    return tuple(side.To for side in answer)
