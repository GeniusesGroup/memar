#!/usr/bin/env python3
# For license and copyright information please see the LEGAL file in the code repository
from __future__ import annotations
from importlib import import_module
from modules.knowledge.label.primitive.declared_label import DeclaredLabel
Label_Act = import_module('modules-plugable.management.task.labels.acts.Act').Label_Act

class Label_Document(DeclaredLabel):
    title = 'document'
    id = '20261017-T131924.468002282Z-B5109D2ABCDCBA79'
    labels = (Label_Act,)

    @classmethod
    def Overview(cls) -> str:
        return 'The task writes or revises a document whose content is already settled.'
