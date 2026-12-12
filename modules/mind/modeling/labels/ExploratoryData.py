#!/usr/bin/env python3
# For license and copyright information please see the LEGAL file in the code repository
from __future__ import annotations
from modules.knowledge.label.primitive.declared_label import DeclaredLabel


class Label_ExploratoryData(DeclaredLabel):
    title = 'exploratory data'
    id = '20261211-T155122.000000010Z-3A3D042CF5CB442C'
    labels = ()

    @classmethod
    def Overview(cls) -> str:
        return """Owner-proposed local label for a value produced while examining acquired or previously derived data by calculation, aggregation, comparison, or inference, to reveal a pattern, hypothesis, or useful view. Record its derivation and source lineage. Here the label names a derived-value role; it does not mean exploratory sampling or Exploratory Data Analysis as a statistical practice, and it does not imply the value must never be persisted."""
