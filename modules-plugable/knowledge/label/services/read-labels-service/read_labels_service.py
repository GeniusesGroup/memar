#!/usr/bin/env python3
# For license and copyright information please see the LEGAL file in the code repository
from __future__ import annotations

from modules.process.scheduler.primitive.invocation import service_invocation
from modules.process.scheduler.primitive.weight import Weight_Normal
from importlib import import_module
from machine.console import fail
from datetime import datetime, timezone
from modules.identity.identifier.adopt import service_id
_m_graph_thing = import_module('modules-plugable.knowledge.label.services.graph_thing')
SERVICE_IDENTIFIER = '20261122-T062807.897149376Z-B53DAE14C4E1117E'


class Read_Labels:

    def __init__(self, opener) -> None:
        self.opener = opener

    def GetServiceIdentifier(self):
        return SERVICE_IDENTIFIER

    def GetTypeIdentifier(self):
        return self.GetServiceIdentifier()

    def summary(self) -> str:
        return 'Read Labels'

    def GetWeight(self):
        return Weight_Normal

    @service_invocation
    def Invoke(self, *, thing=None, word=None, project=None, only_from=None):
        stores = _m_graph_thing.graph_stores(thing, project, self.opener, SERVICE_IDENTIFIER)
        try:
            held = stores.labels.get(stores.thing)
        except _m_graph_thing.REFUSED as refused:
            fail(str(refused))
        return '\n'.join(str(label) for label in held)
