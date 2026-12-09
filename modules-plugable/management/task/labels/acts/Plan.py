#!/usr/bin/env python3
# For license and copyright information please see the LEGAL file in the code repository
from __future__ import annotations
from importlib import import_module
from modules.knowledge.label.primitive.declared_label import DeclaredLabel
Label_Act = import_module('modules-plugable.management.task.labels.acts.Act').Label_Act

class Label_Plan(DeclaredLabel):
    title = 'plan'
    id = '20261126-T165420.145000529Z-93E9FCF377150AF7'
    labels = (Label_Act,)

    @classmethod
    def Overview(cls) -> str:
        return 'A task coordinates other tasks — writes, queues or hands over their plans, or asks for a review of their work.'
