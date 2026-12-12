#!/usr/bin/env python3
# For license and copyright information please see the LEGAL file in the code repository
from __future__ import annotations
from modules.knowledge.label.primitive.declared_label import DeclaredLabel


class Label_AuxiliaryVariable(DeclaredLabel):
    title = 'auxiliary variable'
    id = '20261211-T155122.000000008Z-53912DC9BD264E58'
    labels = ()

    @classmethod
    def Overview(cls) -> str:
        return """In a dynamic stock-and-flow model, marks an intermediate quantity used to express a dependency, calculation, or decision relation among state variables, rates, parameters, and exogenous inputs. It does not accumulate merely by being named; if it has persistence or its own accumulation, model that role as state instead."""
