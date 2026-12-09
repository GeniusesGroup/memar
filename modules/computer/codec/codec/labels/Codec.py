#!/usr/bin/env python3
# For license and copyright information please see the LEGAL file in the code repository
from __future__ import annotations
from modules.knowledge.label.primitive.declared_label import DeclaredLabel


class Label_Codec(DeclaredLabel):
    title = 'codec'
    id = '20261209-T065035.431128000Z-9CDBA6828DDE9F21'
    labels = ()

    @classmethod
    def Overview(cls) -> str:
        return 'A label for the codec domain — turning a value of one kind into a form and a form back into the value.'
