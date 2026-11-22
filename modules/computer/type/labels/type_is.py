#!/usr/bin/env python3
# For license and copyright information please see the LEGAL file in the code repository
from __future__ import annotations
from modules.knowledge.label.primitive.declared_label import DeclaredLabel


class Label_Type_Is(DeclaredLabel):
    title = 'type_is'
    id = '01a201f3-10d4-7bdf-8c60-236153ad78f8'
    labels = ()

    @classmethod
    def Overview(cls) -> str:
        return 'The TypeUUID of the type_is edge: this node Identifier is stored under that Type.'
