#!/usr/bin/env python3
# For license and copyright information please see the LEGAL file in the code repository
from __future__ import annotations
from modules.knowledge.label.primitive.declared_label import DeclaredLabel


class Label_OpenLoopModel(DeclaredLabel):
    title = 'open-loop model'
    id = '20261211-T155122.000000004Z-5A6369E6C21E464B'
    labels = ()

    @classmethod
    def Overview(cls) -> str:
        return """Classifies a stated path in a model: for its declared variables, boundary, and time horizon, the modeled result or output has no return path to affect a later input, decision, or state included in the named path's declared scope. The label is about represented causal structure, not exchange between a System and its environment. A model may contain both open paths and closed loops."""
