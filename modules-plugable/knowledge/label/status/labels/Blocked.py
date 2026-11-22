#!/usr/bin/env python3
# For license and copyright information please see the LEGAL file in the code repository
from __future__ import annotations
from importlib import import_module
from modules.knowledge.label.primitive.declared_label import DeclaredLabel
Label_Status = import_module('modules-plugable.knowledge.label.status.labels.Status').Label_Status

class Label_Blocked(DeclaredLabel):
    title = 'Blocked'
    id = '01a14a04-652b-7a44-a88d-5f132d3b675d'
    labels = (Label_Status,)
    safe = 'No'
    report_ending = 'work has stopped: state the reason and what it awaits'

    @classmethod
    def Overview(cls) -> str:
        return 'Work has stopped for a stated reason, such as a dependency, a needed answer, or another reason the agent records.'
