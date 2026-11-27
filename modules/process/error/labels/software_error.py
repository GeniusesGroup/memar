#!/usr/bin/env python3
# For license and copyright information please see the LEGAL file in the code repository
from __future__ import annotations
from modules.knowledge.label.primitive.declared_label import DeclaredLabel


class Label_Software_Error(DeclaredLabel):
    title = 'software_error'
    id = '01a21d4a-22d9-7109-9903-ec867f560807'
    labels = ()

    @classmethod
    def Overview(cls) -> str:
        return 'The processing Type declares this Error type as a possible result.'
