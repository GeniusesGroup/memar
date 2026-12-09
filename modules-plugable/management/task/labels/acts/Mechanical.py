#!/usr/bin/env python3
# For license and copyright information please see the LEGAL file in the code repository
from __future__ import annotations
from importlib import import_module
from modules.knowledge.label.primitive.declared_label import DeclaredLabel
Label_Act = import_module('modules-plugable.management.task.labels.acts.Act').Label_Act

class Label_Mechanical(DeclaredLabel):
    title = 'mechanical'
    id = '20261017-T131924.469002059Z-BFA44A451F6E5D70'
    labels = (Label_Act,)

    @classmethod
    def Overview(cls) -> str:
        return 'The task searches, counts, moves or rewrites by a rule given to it in full, and no step of it decides anything.'
