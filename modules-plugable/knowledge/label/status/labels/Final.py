#!/usr/bin/env python3
# For license and copyright information please see the LEGAL file in the code repository
from __future__ import annotations
from importlib import import_module
from modules.knowledge.label.primitive.declared_label import DeclaredLabel
Label_Status = import_module('modules-plugable.knowledge.label.status.labels.Status').Label_Status

class Label_Final(DeclaredLabel):
    title = 'Final'
    id = '01a14a04-6525-7362-b4b2-3654fb2c06a6'
    labels = (Label_Status,)
    safe = 'Yes'
    report_ending = None

    @classmethod
    def Overview(cls) -> str:
        return 'Reflected in canonical documentation.'
