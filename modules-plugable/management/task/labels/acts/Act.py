#!/usr/bin/env python3
# For license and copyright information please see the LEGAL file in the code repository
from __future__ import annotations
from modules.knowledge.label.primitive.declared_label import DeclaredLabel
from modules.knowledge.label.labels.LabelKind import Label_LabelKind


class Label_Act(DeclaredLabel):
    title = 'Act'
    id = '20261126-T155801.833000179Z-AEB7F8487E045DD2'
    labels = (Label_LabelKind,)

    @classmethod
    def Overview(cls) -> str:
        return 'A label classifying a kind of work an agent may perform.'
