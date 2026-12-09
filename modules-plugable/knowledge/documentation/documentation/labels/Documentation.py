#!/usr/bin/env python3
# For license and copyright information please see the LEGAL file in the code repository
from __future__ import annotations
from modules.knowledge.label.primitive.declared_label import DeclaredLabel


class Label_Documentation(DeclaredLabel):
    title = 'documentation'
    id = '20261209-T122400.100000000Z-A1B2C3D4E5F60001'
    labels = ()

    @classmethod
    def Overview(cls) -> str:
        return 'A label for the documentation domain — facet conventions, cross-cutting written rules, and documentation checks.'
