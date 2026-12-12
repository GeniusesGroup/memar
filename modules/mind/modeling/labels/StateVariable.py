#!/usr/bin/env python3
# For license and copyright information please see the LEGAL file in the code repository
from __future__ import annotations
from modules.knowledge.label.primitive.declared_label import DeclaredLabel


class Label_StateVariable(DeclaredLabel):
    title = 'state variable'
    id = '20261211-T155122.000000006Z-32962DF944A04603'
    labels = ()

    @classmethod
    def Overview(cls) -> str:
        return """In a dynamic stock-and-flow model, marks a quantity whose current value represents accumulated state and persists between model steps. Its change over the modeled interval is determined by the model's declared inflows and outflows or discrete transitions. The label does not apply universally to every variable or every model."""
