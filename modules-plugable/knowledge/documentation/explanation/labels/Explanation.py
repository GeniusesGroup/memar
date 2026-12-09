#!/usr/bin/env python3
# For license and copyright information please see the LEGAL file in the code repository
from __future__ import annotations
from importlib import import_module
from modules.knowledge.label.primitive.declared_label import DeclaredLabel
Label_Draft = import_module('modules-plugable.knowledge.label.status.labels.Draft').Label_Draft
Label_Proposed = import_module('modules-plugable.knowledge.label.status.labels.Proposed').Label_Proposed
Label_Final = import_module('modules-plugable.knowledge.label.status.labels.Final').Label_Final
Label_Superseded = import_module('modules-plugable.knowledge.label.status.labels.Superseded').Label_Superseded
Label_Rejected = import_module('modules-plugable.knowledge.label.status.labels.Rejected').Label_Rejected
Label_DocumentKind = import_module(
    'modules-plugable.knowledge.documentation.documentation.labels.DocumentKind'
).Label_DocumentKind

class Label_Explanation(DeclaredLabel):
    title = 'Explanation'
    id = '20261017-T131924.474002561Z-8A01000000000001'
    labels = (Label_DocumentKind,)

    @classmethod
    def statuses(cls) -> tuple[type, ...]:
        return (Label_Draft, Label_Proposed, Label_Final, Label_Superseded, Label_Rejected)

    @classmethod
    def Overview(cls) -> str:
        return 'An Explanation-facet document carries Status as Status-kind labels on its record.'
