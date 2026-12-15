#!/usr/bin/env python3
# For license and copyright information please see the LEGAL file in the code repository
from __future__ import annotations
from importlib import import_module
from machine.console import fail
_m_graph_thing = import_module('modules-plugable.knowledge.label.services.graph_thing')
label_of = import_module('modules-plugable.knowledge.label.services.attach-label-service.attach_label_service').label_of
detach = import_module('modules.knowledge.label.services.detach-label.detach_label').detach
SERVICE_UUID = 'cd44554e-901e-500d-ab3c-3cfaf91828d7'


class Detach_Label:

    def __init__(self, opener) -> None:
        self.opener = opener

    def GetServiceIdentifier(self):
        return SERVICE_UUID

    def GetOperationIdentifier(self):
        return self.GetServiceIdentifier()

    def GetTypeIdentifier(self):
        return self.GetServiceIdentifier()

    def summary(self) -> str:
        return 'Detach Label'

    def do(self, *, thing=None, word=None, project=None, only_from=None):
        if word is None:
            fail(f'service {SERVICE_UUID} needs thing and word')
        stores = _m_graph_thing.graph_stores(thing, project, self.opener, SERVICE_UUID)
        label = label_of(word)
        try:
            detach(stores.labels, stores.thing, label)
        except _m_graph_thing.REFUSED as refused:
            fail(str(refused))
        return f'{thing}  label {label}  detached'
