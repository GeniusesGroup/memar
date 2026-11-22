#!/usr/bin/env python3
# For license and copyright information please see the LEGAL file in the code repository
from __future__ import annotations
from importlib import import_module
from modules.knowledge.label.primitive.declared_label import DeclaredLabel
Label_Status = import_module('modules-plugable.knowledge.label.status.labels.Status').Label_Status

class Label_Paused(DeclaredLabel):
    title = 'Paused'
    id = '01a14a04-652a-76eb-beb2-33541b611374'
    labels = (Label_Status,)
    safe = 'No'
    report_ending = None

    @classmethod
    def Overview(cls) -> str:
        return 'Stopped temporarily; resumption is expected.'
