#!/usr/bin/env python3
# For license and copyright information please see the LEGAL file in the code repository
from __future__ import annotations

from modules.knowledge.label.primitive.declared_label import DeclaredLabel


class Label_Programming_Language(DeclaredLabel):
    title = 'Programming_Language'
    id = '20261216-T092018.750087400Z-6A63249ADCB443BC'
    labels = ()

    @classmethod
    def Overview(cls) -> str:
        return "A language whose conventions express computations for interpretation or translation by a defined execution system."

