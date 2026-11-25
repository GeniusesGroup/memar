#!/usr/bin/env python3
# For license and copyright information please see the LEGAL file in the code repository
from __future__ import annotations
from importlib import import_module
_m_graph = import_module('modules-plugable.math.graph.graph')
_m_store = import_module('modules.computer.memory.store.protocol.store')
_m_types = import_module('modules.knowledge.content.services.provenance.graph_types')
_m_prov = import_module('modules.knowledge.content.services.provenance.provenance')
Graph_PutEdge = _m_graph.Graph_PutEdge
Graph_ListSidesQuery = _m_graph.Graph_ListSidesQuery
LAYOUT_COMPACT = _m_graph.LAYOUT_COMPACT
PRODUCED_BY = _m_types.PRODUCED_BY
PRODUCES = _m_types.PRODUCES
content_node = _m_types.content_node
user_node = _m_types.user_node
fields_bytes = _m_types.fields_bytes
fields_of = _m_types.fields_of
ProvenanceAttachment = _m_prov.ProvenanceAttachment


def put_produced_by(graph, content_id: str, attachment: ProvenanceAttachment):
    frm = content_node(content_id)
    to = user_node(attachment.user_id)
    edge = Graph_PutEdge(
        graph.layout if getattr(graph, 'layout', None) else LAYOUT_COMPACT,
        frm,
        PRODUCED_BY,
        to,
        PRODUCES,
        fields_bytes(
            attachment.user_id,
            attachment.model_version,
            attachment.bag_content_ids,
            attachment.adaptor,
        ),
    )
    result = graph.put_edge(edge)
    if isinstance(result, (_m_store.Refused, _m_store.Unavailable, _m_store.Conflict)):
        raise RuntimeError(result)
    return result


def get_produced_by(graph, content_id: str) -> ProvenanceAttachment | None:
    listed = graph.list_sides(Graph_ListSidesQuery(content_node(content_id), PRODUCED_BY))
    if isinstance(listed, (_m_store.Refused, _m_store.Unavailable)):
        raise RuntimeError(listed)
    if not listed:
        return None
    held = fields_of(listed[0].Fields)
    return ProvenanceAttachment(
        user_id=held['author'],
        model_version=held['model_version'],
        bag_content_ids=held['bag_content_ids'],
        adaptor=held['adaptor'],
    )
