#!/usr/bin/env python3
# For license and copyright information please see the LEGAL file in the code repository
from __future__ import annotations
from importlib import import_module
from modules.knowledge.label.primitive.declared_label import DeclaredLabel
Label_Active = import_module('modules-plugable.knowledge.label.status.labels.Active').Label_Active
Label_Paused = import_module('modules-plugable.knowledge.label.status.labels.Paused').Label_Paused
Label_Blocked = import_module('modules-plugable.knowledge.label.status.labels.Blocked').Label_Blocked
Label_Complete = import_module('modules-plugable.knowledge.label.status.labels.Complete').Label_Complete
Label_DocumentKind = import_module(
    'modules-plugable.knowledge.documentation.documentation.labels.DocumentKind'
).Label_DocumentKind

class Label_Handoff(DeclaredLabel):
    title = 'Handoff'
    id = '20261017-T131924.474002561Z-8A01000000000004'
    labels = (Label_DocumentKind,)

    @classmethod
    def statuses(cls) -> tuple[type, ...]:
        return (Label_Active, Label_Paused, Label_Blocked, Label_Complete)

    @classmethod
    def Overview(cls) -> str:
        return 'A handoff content of a task; the task holds Status.'
