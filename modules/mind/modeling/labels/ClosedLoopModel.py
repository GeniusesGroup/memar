#!/usr/bin/env python3
# For license and copyright information please see the LEGAL file in the code repository
from __future__ import annotations
from modules.knowledge.label.primitive.declared_label import DeclaredLabel


class Label_ClosedLoopModel(DeclaredLabel):
    title = 'closed-loop model'
    id = '20261211-T155122.000000005Z-1FBBCAD9B4B5472C'
    labels = ()

    @classmethod
    def Overview(cls) -> str:
        return """Classifies a stated path in a model: for its declared variables, boundary, and time horizon, a modeled result or output returns, directly or through intermediate relationships, to affect a later input, decision, or state included in the named path's declared scope. The label is about represented causal structure, not environmental openness; it does not assert that the model captures every real feedback path."""
