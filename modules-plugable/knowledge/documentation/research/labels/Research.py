#!/usr/bin/env python3
# For license and copyright information please see the LEGAL file in the code repository
from __future__ import annotations
from importlib import import_module
from modules.knowledge.label.primitive.declared_label import DeclaredLabel
Label_Active = import_module('modules-plugable.knowledge.label.status.labels.Active').Label_Active
Label_Paused = import_module('modules-plugable.knowledge.label.status.labels.Paused').Label_Paused
Label_Complete = import_module('modules-plugable.knowledge.label.status.labels.Complete').Label_Complete
Label_Withdrawn = import_module('modules-plugable.knowledge.label.status.labels.Withdrawn').Label_Withdrawn
Label_DocumentKind = import_module(
    'modules-plugable.knowledge.documentation.documentation.labels.DocumentKind'
).Label_DocumentKind

class Label_Research(DeclaredLabel):
    title = 'Research'
    id = '20261017-T131924.474002561Z-8A01000000000005'
    labels = (Label_DocumentKind,)

    @classmethod
    def statuses(cls) -> tuple[type, ...]:
        return (Label_Active, Label_Paused, Label_Complete, Label_Withdrawn)

    @classmethod
    def Overview(cls) -> str:
        return 'A research content: may sit on a task timeline or belong to a module; not a task of its own.'
