#!/usr/bin/env python3
# For license and copyright information please see the LEGAL file in the code repository
from __future__ import annotations
from modules.knowledge.label.primitive.declared_label import DeclaredLabel


class Label_IsolatedSystem(DeclaredLabel):
    title = 'isolated system'
    id = '20261211-T155122.000000003Z-582C1186F08841C3'
    labels = ()

    @classmethod
    def Overview(cls) -> str:
        return """Classifies a System of interest as having no exchange across its declared boundary in any relevant channel specified by the model. In thermodynamics, neither matter nor energy crosses; in wider systems reasoning, state which forms of exchange are within scope. Isolation is often an analytical idealization. This label does not mean merely that one named relationship between two Systems carries no influence, and it does not classify an internal feedback loop."""
