#!/usr/bin/env python3
# For license and copyright information please see the LEGAL file in the code repository
from __future__ import annotations
from importlib import import_module
from modules.knowledge.label.primitive.declared_label import DeclaredLabel
Label_Queued = import_module('modules-plugable.knowledge.label.status.labels.Queued').Label_Queued
Label_Active = import_module('modules-plugable.knowledge.label.status.labels.Active').Label_Active
Label_Blocked = import_module('modules-plugable.knowledge.label.status.labels.Blocked').Label_Blocked
Label_Complete = import_module('modules-plugable.knowledge.label.status.labels.Complete').Label_Complete
Label_DocumentKind = import_module(
    'modules-plugable.knowledge.documentation.documentation.labels.DocumentKind'
).Label_DocumentKind

class Label_Plan(DeclaredLabel):
    title = 'Plan'
    id = '20261017-T131924.474002561Z-8A01000000000002'
    labels = (Label_DocumentKind,)

    @classmethod
    def statuses(cls) -> tuple[type, ...]:
        return (Label_Queued, Label_Active, Label_Blocked, Label_Complete)

    @classmethod
    def Overview(cls) -> str:
        return ('A task plan holds the task Status; the plan content does not repeat it. '
                'A consumer that needs the current Plan uses the Thing.Supersedes relation: '
                'the current Plan is one no other Content supersedes. Timeline order alone '
                'does not establish currentness.')
