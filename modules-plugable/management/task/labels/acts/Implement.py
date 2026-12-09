#!/usr/bin/env python3
# For license and copyright information please see the LEGAL file in the code repository
from __future__ import annotations
from importlib import import_module
from modules.knowledge.label.primitive.declared_label import DeclaredLabel
Label_Act = import_module('modules-plugable.management.task.labels.acts.Act').Label_Act

class Label_Implement(DeclaredLabel):
    title = 'implement'
    id = '20261017-T131924.467003838Z-98AC0E9E47DC1376'
    labels = (Label_Act,)

    @classmethod
    def Overview(cls) -> str:
        return 'The task builds or changes code, a test or a tool whose design is already settled, one checked step at a time.'
