#!/usr/bin/env python3
# For license and copyright information please see the LEGAL file in the code repository
from __future__ import annotations
from modules.knowledge.label.primitive.declared_label import DeclaredLabel


class Label_GoalSeekingSystem(DeclaredLabel):
    title = 'goal-seeking system'
    id = '20261211-T194624.000000001Z-55C7B8DA9D77419A'
    labels = ()

    @classmethod
    def Overview(cls) -> str:
        return """A theory-specific classification based on Ackoff's systems taxonomy. Marks a System that can select among different behaviors in response to events or states and can continue changing its behavior under a stated environment until a specified outcome is produced. Producing that outcome is the System's goal in this classification. The label does not claim that the System chooses its own ends; that stronger capacity belongs to Ackoff's purposeful-system distinction. State the boundary, relevant states and events, environment, outcome, and evidence for the responsive behavior. This is not a universal definition of System and does not by itself establish environmental openness or a closed feedback loop. Source: Ackoff, “Towards a System of Systems Concepts,” Management Science 17(11), 1971, https://doi.org/10.1287/mnsc.17.11.661."""
