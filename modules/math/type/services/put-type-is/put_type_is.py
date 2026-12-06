#!/usr/bin/env python3
# For license and copyright information please see the LEGAL file in the code repository
from __future__ import annotations
import uuid
from importlib import import_module
from typing import Any
from modules.computer.type.labels.classifies import Label_Classifies
from modules.computer.type.labels.type_is import Label_Type_Is

_m_graph = import_module('modules-plugable.computer.memory.store.graph.graph')
Graph_PutEdge = _m_graph.Graph_PutEdge
TYPE_IS = uuid.UUID(Label_Type_Is.id).bytes
CLASSIFIES = uuid.UUID(Label_Classifies.id).bytes


def put_type_is(graph, node: bytes, type_id: bytes) -> Any:
    """Puts (node)-[:type_is]->(type) and (type)-[:classifies]->(node)."""
    return graph.put_edge(Graph_PutEdge(graph.layout, node, TYPE_IS, type_id, CLASSIFIES))
