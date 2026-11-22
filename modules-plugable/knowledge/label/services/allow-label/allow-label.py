#!/usr/bin/env python3
# For license and copyright information please see the LEGAL file in the code repository
from __future__ import annotations
from importlib import import_module

_relation = import_module('modules.knowledge.label.edges.label-allowed.relation')
_graph = import_module('modules-plugable.computer.memory.store.graph.graph')
_store = import_module('modules.computer.memory.store.protocol.store')
_errors = import_module('modules-plugable.knowledge.label.services.graph_errors')


def allow(graph, label: bytes, subject: bytes) -> None:
    edge = _graph.Graph_PutEdge(graph.layout, label, _relation.LABEL_ALLOWED_IN, subject, _relation.ALLOWED_LABEL_IS, b'')
    result = graph.put_edge(edge)
    if isinstance(result, _store.Conflict):
        raise _errors.GraphLabel_Error_Changed()
    if isinstance(result, (_store.Refused, _store.Unavailable)):
        raise _errors.GraphLabel_Error_Refused(result)
