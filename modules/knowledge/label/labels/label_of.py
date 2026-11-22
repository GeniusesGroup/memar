#!/usr/bin/env python3
# For license and copyright information please see the LEGAL file in the code repository
from __future__ import annotations
from modules.knowledge.label.primitive.declared_label import DeclaredLabel


class Label_Label_Of(DeclaredLabel):
    title = 'label_of'
    id = '01a201ef-be78-7495-b469-47399c8aed39'
    labels = ()

    @classmethod
    def Overview(cls) -> str:
        return "The reverse edge of label: from a label's vertex to each thing that carries it."
