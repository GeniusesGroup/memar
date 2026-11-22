#!/usr/bin/env python3
# For license and copyright information please see the LEGAL file in the code repository
from __future__ import annotations
from importlib import import_module
from modules.knowledge.label.primitive.declared_label import DeclaredLabel
Label_Status = import_module('modules-plugable.knowledge.label.status.labels.Status').Label_Status

class Label_Proposed(DeclaredLabel):
    title = 'Proposed'
    id = '01a14a04-6524-7dda-8f7d-d0005f0d99d4'
    labels = (Label_Status,)
    safe = 'Not yet'
    report_ending = None

    @classmethod
    def Overview(cls) -> str:
        return 'Design discussion reached consensus; ready for final review before being reflected in canonical documentation.'
