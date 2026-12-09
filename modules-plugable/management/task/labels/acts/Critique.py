#!/usr/bin/env python3
# For license and copyright information please see the LEGAL file in the code repository
from __future__ import annotations
from importlib import import_module
from modules.knowledge.label.primitive.declared_label import DeclaredLabel
Label_Act = import_module('modules-plugable.management.task.labels.acts.Act').Label_Act

class Label_Critique(DeclaredLabel):
    title = 'critique'
    id = '20261017-T131924.466001727Z-B48E4B7CC539BF44'
    labels = (Label_Act,)

    @classmethod
    def Overview(cls) -> str:
        return 'The task judges work it did not make against the documents that govern that work, and returns a verdict on each part.'
