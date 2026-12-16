#!/usr/bin/env python3
# For license and copyright information please see the LEGAL file in the code repository
from __future__ import annotations

from modules.process.scheduler.primitive.invocation import service_invocation
from modules.process.scheduler.primitive.weight import Weight_Normal
from modules.identity.identifier.spelling import parse
from importlib import import_module
from machine.console import fail
set_status_service = import_module('modules-plugable.knowledge.label.status.services.set-status.set_status')
read_status_service = import_module('modules-plugable.knowledge.label.status.services.read-status.read_status')
status_widget = import_module('modules-plugable.knowledge.label.status.widgets.status.status').status
status_words = import_module('modules-plugable.management.task.services.task_thing_services').status_words
graph_thing = import_module('modules-plugable.knowledge.label.services.graph_thing')
wired_opener = import_module('modules-plugable.knowledge.label.services.graph-wiring.graph_wiring').wired_opener


class _ByText:

    def __init__(self, labels) -> None:
        self.labels = labels

    def get(self, thing: str):
        return self.labels.get(parse(thing))

    def put(self, thing: str, labels) -> None:
        self.labels.put(parse(thing), labels)

    def edit(self, thing: str, make) -> None:
        self.labels.edit(parse(thing), make)


def _store_for(thing, project, opener, service_id: str):
    stores = graph_thing.graph_stores(thing, project, opener, service_id)
    return _ByText(stores.labels)


class Set_Status:

    def __init__(self, opener=None) -> None:
        self.opener = opener or wired_opener

    def GetServiceIdentifier(self):
        return set_status_service.SERVICE_SET

    def GetTypeIdentifier(self):
        return self.GetServiceIdentifier()

    def summary(self) -> str:
        return 'Set Status'

    def GetWeight(self):
        return Weight_Normal

    @service_invocation
    def Invoke(self, *, thing=None, word=None, project=None, only_from=None):
        if word is None:
            fail(f'service {set_status_service.SERVICE_SET} needs thing and word')
        store = _store_for(thing, project, self.opener, set_status_service.SERVICE_SET)
        try:
            return status_widget(store, thing, status_words(), word, only_from)
        except graph_thing.REFUSED as refused:
            fail(str(refused))


class Read_Status:

    def __init__(self, opener=None) -> None:
        self.opener = opener or wired_opener

    def GetServiceIdentifier(self):
        return read_status_service.SERVICE_READ

    def GetTypeIdentifier(self):
        return self.GetServiceIdentifier()

    def summary(self) -> str:
        return 'Read Status'

    def GetWeight(self):
        return Weight_Normal

    @service_invocation
    def Invoke(self, *, thing=None, word=None, project=None, only_from=None):
        store = _store_for(thing, project, self.opener, read_status_service.SERVICE_READ)
        try:
            return status_widget(store, thing, status_words())
        except graph_thing.REFUSED as refused:
            fail(str(refused))


def register_services(services, opener=None) -> None:
    held = opener or wired_opener
    services.register(Set_Status(held))
    services.register(Read_Status(held))
