#!/usr/bin/env python3
# For license and copyright information please see the LEGAL file in the code repository
from __future__ import annotations
from importlib import import_module
from modules.knowledge.label.primitive.declared_label import DeclaredLabel
Label_Act = import_module('modules-plugable.management.task.labels.acts.Act').Label_Act

class Label_Design(DeclaredLabel):
    title = 'design'
    id = '20261017-T131924.465000981Z-8EEB6E37DDCE016D'
    labels = (Label_Act,)

    @classmethod
    def Overview(cls) -> str:
        return 'The task decides what something is — a concept, an abstraction, a protocol, a language construct, a rule — or chooses between proposals for one, before anything is built from it.'
