#!/usr/bin/env python3
# For license and copyright information please see the LEGAL file in the code repository
from __future__ import annotations
from importlib import import_module
_m_graph = import_module('modules-plugable.math.graph.graph')
_m_store = import_module('modules.computer.memory.store.protocol.store')
_m_types = import_module('modules.knowledge.content.edges.preparation.graph_types')
_m_prep = import_module('modules.knowledge.content.services.prepare.prepare')
Graph_PutEdge = _m_graph.Graph_PutEdge
Graph_ListSidesQuery = _m_graph.Graph_ListSidesQuery
LAYOUT_COMPACT = _m_graph.LAYOUT_COMPACT
HAS_PREPARATION = _m_types.HAS_PREPARATION
PREPARATION_OF = _m_types.PREPARATION_OF
content_node = _m_types.content_node
artifact_node = _m_types.artifact_node
fields_bytes = _m_types.fields_bytes
fields_of = _m_types.fields_of
PreparationArtifact = _m_prep.PreparationArtifact
EDGE_HAS_PREPARATION = _m_prep.EDGE_HAS_PREPARATION


def put_has_preparation(graph, artifact: PreparationArtifact):
    if artifact.is_content:
        raise ValueError('preparation artifact must not be Content')
    frm = content_node(artifact.content_id)
    to = artifact_node(artifact.artifact_id)
    edge = Graph_PutEdge(
        graph.layout if getattr(graph, 'layout', None) else LAYOUT_COMPACT,
        frm,
        HAS_PREPARATION,
        to,
        PREPARATION_OF,
        fields_bytes(
            artifact.artifact_id,
            artifact.kind,
            artifact.prepared_from_hash,
            artifact.preparer_tag,
            artifact.body,
        ),
    )
    result = graph.put_edge(edge)
    if isinstance(result, (_m_store.Refused, _m_store.Unavailable, _m_store.Conflict)):
        raise RuntimeError(result)
    return result


def list_has_preparation(graph, content_id: str) -> list:
    listed = graph.list_sides(Graph_ListSidesQuery(content_node(content_id), HAS_PREPARATION))
    if isinstance(listed, (_m_store.Refused, _m_store.Unavailable)):
        raise RuntimeError(listed)
    out = []
    for side in listed:
        held = fields_of(side.Fields)
        out.append(PreparationArtifact(
            artifact_id=held['artifact_id'],
            content_id=content_id,
            kind=held['kind'],
            prepared_from_hash=held['prepared_from_hash'],
            preparer_tag=held['preparer_tag'],
            body=held['body'],
            is_content=False,
            edge=EDGE_HAS_PREPARATION,
        ))
    return out
