#!/usr/bin/env python3
# For license and copyright information please see the LEGAL file in the code repository
from __future__ import annotations
from modules.knowledge.label.primitive.declared_label import DeclaredLabel


class Label_ClosedSystem(DeclaredLabel):
    title = 'closed system'
    id = '20261211-T155122.000000002Z-664E08B4E95C477C'
    labels = ()

    @classmethod
    def Overview(cls) -> str:
        return """Classifies a System of interest in relation to its selected environment across a declared boundary, under an explicitly named convention. State which kinds of exchange are excluded and which remain possible. For example, Systems Practice may describe a system as closed to environmental inputs, while thermodynamics calls a system closed when matter cannot cross its boundary although energy can. These are distinct criteria. System Dynamics also uses closed-system language for models without exogenous-variable influence; that modeling convention does not by itself establish environmental exchange for this System label. This label does not mean that influence flows in only one direction between two Systems, and it does not classify an internal feedback loop."""
