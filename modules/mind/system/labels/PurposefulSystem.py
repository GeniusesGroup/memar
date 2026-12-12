#!/usr/bin/env python3
# For license and copyright information please see the LEGAL file in the code repository
from __future__ import annotations
from modules.knowledge.label.primitive.declared_label import DeclaredLabel


class Label_PurposefulSystem(DeclaredLabel):
    title = 'purposeful system'
    id = '20261211-T194624.000000002Z-28A74D3F9CFE47A8'
    labels = ()

    @classmethod
    def Overview(cls) -> str:
        return """A theory-specific classification based on Ackoff's systems taxonomy. Marks a System with the capacity to select ends as well as means: under the same relevant conditions it can select among different outcomes and can change which goal it pursues without a change in those conditions. The label names a capacity attributed to the System, not merely an outcome an observer, owner, or designer wants from it. It is stronger than goal-seeking in Ackoff's classification, where the System selects behavior to produce a specified goal but does not choose the goal itself. State the System boundary, conditions, candidate outcomes, evidence of end selection, and the Ackoff-derived convention being used. This is not a universal prerequisite for System-hood. Source: Ackoff, “Towards a System of Systems Concepts,” Management Science 17(11), 1971, https://doi.org/10.1287/mnsc.17.11.661."""
