#!/usr/bin/env python3
# For license and copyright information please see the LEGAL file in the code repository
from __future__ import annotations
from modules.knowledge.label.primitive.declared_label import DeclaredLabel


class Label_AcquiredData(DeclaredLabel):
    title = 'acquired data'
    id = '20261211-T155122.000000009Z-9776E2E735F242B4'
    labels = ()

    @classmethod
    def Overview(cls) -> str:
        return """Marks a data value admitted from an identified source without deriving that value from other data already represented in the current model. Record source and observation context where relevant. Being acquired does not imply that the value is accurate, complete, immutable, or independently modeled."""
