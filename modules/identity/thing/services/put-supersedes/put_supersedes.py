#!/usr/bin/env python3
# For license and copyright information please see the LEGAL file in the code repository
from __future__ import annotations
from modules.identity.identifier.spelling import parse
from importlib import import_module
from typing import Any
from modules.identity.thing.labels.superseded_by import Label_Superseded_By
from modules.identity.thing.labels.supersedes import Label_Supersedes

_m_graph = import_module('modules-plugable.math.graph.graph')
Graph_PutEdge = _m_graph.Graph_PutEdge
ABSENT = _m_graph.ABSENT
SUPERSEDES = parse(Label_Supersedes.id)
SUPERSEDED_BY = parse(Label_Superseded_By.id)


def put_supersedes(graph, newer: bytes, earlier: bytes) -> Any:
    """Puts (newer)-[:supersedes]->(earlier) with reverse, expecting earlier's superseded_by empty."""
    return graph.put_edge(Graph_PutEdge(
        graph.layout,
        newer,
        SUPERSEDES,
        earlier,
        SUPERSEDED_BY,
        ExpectTo=ABSENT,
    ))
