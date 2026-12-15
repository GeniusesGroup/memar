#!/usr/bin/env python3
# For license and copyright information please see the LEGAL file in the code repository
from __future__ import annotations
from importlib import import_module
from machine.console import fail
_m_graph_thing = import_module('modules-plugable.knowledge.label.services.graph_thing')
SERVICE_UUID = '711433c0-7a70-53d7-b53d-ae14c4e1117e'


class Read_Labels:

    def __init__(self, opener) -> None:
        self.opener = opener

    def GetServiceIdentifier(self):
        return SERVICE_UUID

    def GetOperationIdentifier(self):
        return self.GetServiceIdentifier()

    def GetTypeIdentifier(self):
        return self.GetServiceIdentifier()

    def summary(self) -> str:
        return 'Read Labels'

    def do(self, *, thing=None, word=None, project=None, only_from=None):
        stores = _m_graph_thing.graph_stores(thing, project, self.opener, SERVICE_UUID)
        try:
            held = stores.labels.get(stores.thing)
        except _m_graph_thing.REFUSED as refused:
            fail(str(refused))
        return '\n'.join(str(label) for label in held)
