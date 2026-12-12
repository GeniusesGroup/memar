#!/usr/bin/env python3
# For license and copyright information please see the LEGAL file in the code repository
from __future__ import annotations
from modules.knowledge.label.primitive.declared_label import DeclaredLabel


class Label_RateVariable(DeclaredLabel):
    title = 'rate variable'
    id = '20261211-T155122.000000007Z-2ECAB0BEFAF041A4'
    labels = ()

    @classmethod
    def Overview(cls) -> str:
        return """In a dynamic stock-and-flow model, marks a quantity that expresses change in a named state variable per modeled time unit or an amount entering or leaving that state per time unit. Its unit must be compatible with the state quantity and time basis. The label identifies change, not the accumulated state."""
