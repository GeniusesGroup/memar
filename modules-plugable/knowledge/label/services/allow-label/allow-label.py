#!/usr/bin/env python3
# For license and copyright information please see the LEGAL file in the code repository
from __future__ import annotations

from modules.process.scheduler.primitive.invocation import service_invocation
from modules.process.scheduler.primitive.weight import Weight_Normal
from importlib import import_module
from datetime import datetime, timezone
from machine.console import fail
from modules.identity.identifier.adopt import service_id
from modules.identity.identifier.spelling import parse
_graph_thing = import_module('modules-plugable.knowledge.label.services.graph_thing')
_label_service = import_module('modules-plugable.knowledge.label.services.attach-label-service.attach_label_service')

_relation = import_module('modules.knowledge.label.edges.label-allowed.relation')
_graph = import_module('modules-plugable.math.graph.graph')
_store = import_module('modules.computer.memory.store.protocol.store')
_errors = import_module('modules-plugable.knowledge.label.services.graph_errors')
SERVICE_IDENTIFIER = '20261126-T155614.586000501Z-B70371F5A8F2B0E5'


def allow(graph, label: bytes, subject: bytes) -> None:
    edge = _graph.Graph_PutEdge(graph.layout, label, _relation.LABEL_ALLOWED_IN, subject, _relation.ALLOWED_LABEL_IS, b'')
    result = graph.put_edge(edge)
    if isinstance(result, _store.Conflict):
        raise _errors.GraphLabel_Error_Changed()
    if isinstance(result, (_store.Refused, _store.Unavailable)):
        raise _errors.GraphLabel_Error_Refused(result)


class Allow_Label:
    """Label-domain writer for a Label policy edge."""

    def __init__(self, opener) -> None:
        self.opener = opener

    def GetServiceIdentifier(self):
        return SERVICE_IDENTIFIER

    def GetTypeIdentifier(self):
        return self.GetServiceIdentifier()

    def summary(self) -> str:
        return 'Allow Label'

    def GetWeight(self):
        return Weight_Normal

    @service_invocation
    def Invoke(self, *, thing=None, word=None, project=None, only_from=None):
        del only_from
        if word is None:
            fail(f'service {SERVICE_IDENTIFIER} needs subject Identifier and Label')
        stores = _graph_thing.graph_stores(thing, project, self.opener, SERVICE_IDENTIFIER)
        label = _label_service.label_of(word)
        try:
            allow(stores.graph, parse(label.id), stores.thing)
        except _graph_thing.REFUSED as refused:
            fail(str(refused))
        return f'Identifier {thing}  allows label {label}'
