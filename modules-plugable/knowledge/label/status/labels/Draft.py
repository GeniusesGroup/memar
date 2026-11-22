#!/usr/bin/env python3
# For license and copyright information please see the LEGAL file in the code repository
from __future__ import annotations
from importlib import import_module
from modules.knowledge.label.primitive.declared_label import DeclaredLabel
Label_Status = import_module('modules-plugable.knowledge.label.status.labels.Status').Label_Status

class Label_Draft(DeclaredLabel):
    title = 'Draft'
    id = '01a14a04-6523-7916-969a-cedf7ef62566'
    labels = (Label_Status,)
    safe = 'No'
    report_ending = None

    @classmethod
    def Overview(cls) -> str:
        return "Direction is not yet settled; real, unresolved questions remain, each a question content on the timeline of a task."
