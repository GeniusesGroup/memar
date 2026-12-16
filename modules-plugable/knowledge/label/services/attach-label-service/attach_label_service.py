#!/usr/bin/env python3
# For license and copyright information please see the LEGAL file in the code repository
from __future__ import annotations

from modules.process.scheduler.primitive.invocation import service_invocation
from modules.process.scheduler.primitive.weight import Weight_Normal
from importlib import import_module
from machine.console import fail
from modules.knowledge.label.primitive.declared_label import DeclaredLabel
from modules.knowledge.label.primitive.label import Label
_m_graph_thing = import_module('modules-plugable.knowledge.label.services.graph_thing')
attach = import_module('modules.knowledge.label.services.attach-label.attach_label').attach
_accepted = import_module('modules-plugable.knowledge.label.services.accepted-labels.accepted-labels')
_identifier = import_module('modules.identity.identifier.spelling')
from datetime import datetime, timezone
from modules.identity.identifier.adopt import service_id
SERVICE_IDENTIFIER = '20261122-T062807.261274563Z-9A576BE190163752'


def label_of(word: str) -> Label:
    written = Label.read(word)
    if written is not None:
        return written
    wanted = word.strip().lower()
    for held in DeclaredLabel.all_declared():
        if wanted in (held.id.lower(), held.title.lower()):
            return held.as_label
    fail(f'service {SERVICE_IDENTIFIER} takes a declared label by its id or title, or a label written title(id); {word!r} is none')


def accepted_by_policy(label: Label, accepted_ids) -> bool:
    """A Label is attachable when its identity or one directly declared Label is accepted."""
    accepted = {_identifier.text(each) if isinstance(each, bytes) else str(each) for each in accepted_ids}
    if label.id in accepted:
        return True
    declaration = DeclaredLabel.of(label)
    return declaration is not None and any(member.id in accepted for member in declaration.labels)


class Attach_Label:

    def __init__(self, opener) -> None:
        self.opener = opener

    def GetServiceIdentifier(self):
        return SERVICE_IDENTIFIER

    def GetTypeIdentifier(self):
        return self.GetServiceIdentifier()

    def summary(self) -> str:
        return 'Attach Label'

    def GetWeight(self):
        return Weight_Normal

    @service_invocation
    def Invoke(self, *, thing=None, word=None, project=None, only_from=None):
        if word is None:
            fail(f'service {SERVICE_IDENTIFIER} needs thing and word')
        stores = _m_graph_thing.graph_stores(thing, project, self.opener, SERVICE_IDENTIFIER)
        label = label_of(word)
        try:
            accepted = _accepted.read(stores.graph, stores.thing)
            if not accepted_by_policy(label, accepted):
                fail(f'Label {label.title!r} is not allowed on Identifier {thing!r}; Label_Accepted found no matching policy edge')
        except _m_graph_thing.REFUSED as refused:
            fail(str(refused))
        try:
            attach(stores.labels, stores.thing, label)
        except _m_graph_thing.REFUSED as refused:
            fail(str(refused))
        return f'{thing}  label {label}'
