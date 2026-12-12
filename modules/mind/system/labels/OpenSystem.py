#!/usr/bin/env python3
# For license and copyright information please see the LEGAL file in the code repository
from __future__ import annotations
from modules.knowledge.label.primitive.declared_label import DeclaredLabel


class Label_OpenSystem(DeclaredLabel):
    title = 'open system'
    id = '20261211-T155122.000000001Z-75A3E31703494137'
    labels = ()

    @classmethod
    def Overview(cls) -> str:
        return """Classifies a System of interest in relation to its selected environment across a declared boundary. Under the stated disciplinary or modeling convention, one or more named kinds of exchange cross that boundary. State which channels are considered—such as matter, energy, information, or other influence—and whether each exchange enters the System, leaves it, or does both. This label does not mean merely that influence flows in both directions between two Systems, and it does not classify an internal feedback loop. Open-system criteria vary by field, so the convention and boundary must be stated."""
