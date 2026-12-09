#!/usr/bin/env python3
# For license and copyright information please see the LEGAL file in the code repository
from __future__ import annotations
from importlib import import_module
from modules.knowledge.label.primitive.declared_label import DeclaredLabel
Label_Act = import_module('modules-plugable.management.task.labels.acts.Act').Label_Act

class Label_Answer(DeclaredLabel):
    title = 'answer'
    id = '20261126-T165420.145002052Z-B3D5815796E72294'
    labels = (Label_Act,)

    @classmethod
    def Overview(cls) -> str:
        return 'A question is answered in the conversation itself.'
