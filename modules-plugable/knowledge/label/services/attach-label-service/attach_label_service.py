#!/usr/bin/env python3
# For license and copyright information please see the LEGAL file in the code repository
from __future__ import annotations
from importlib import import_module
from machine.console import fail
from modules.knowledge.label.primitive.declared_label import DeclaredLabel
from modules.knowledge.label.primitive.label import Label
_m_graph_thing = import_module('modules-plugable.knowledge.label.services.graph_thing')
attach = import_module('modules.knowledge.label.services.attach-label.attach_label').attach
SERVICE_UUID = '4b2d85c3-fc90-5183-9a57-6be190163752'


def label_of(word: str) -> Label:
    written = Label.read(word)
    if written is not None:
        return written
    wanted = word.strip().lower()
    for held in DeclaredLabel.all_declared():
        if wanted in (held.id.lower(), held.title.lower()):
            return held.as_label
    fail(f'service {SERVICE_UUID} takes a declared label by its id or title, or a label written title(id); {word!r} is none')


class Attach_Label:

    def __init__(self, opener) -> None:
        self.opener = opener

    def GetServiceIdentifier(self):
        return SERVICE_UUID

    def GetOperationIdentifier(self):
        return self.GetServiceIdentifier()

    def GetTypeIdentifier(self):
        return self.GetServiceIdentifier()

    def summary(self) -> str:
        return 'Attach Label'

    def do(self, *, thing=None, word=None, project=None, only_from=None):
        if word is None:
            fail(f'service {SERVICE_UUID} needs thing and word')
        stores = _m_graph_thing.graph_stores(thing, project, self.opener, SERVICE_UUID)
        label = label_of(word)
        try:
            attach(stores.labels, stores.thing, label)
        except _m_graph_thing.REFUSED as refused:
            fail(str(refused))
        return f'{thing}  label {label}'
