#!/usr/bin/env python3
# For license and copyright information please see the LEGAL file in the code repository
from __future__ import annotations
from modules.knowledge.label.primitive.declared_label import DeclaredLabel


class Label_Error_Raised_By(DeclaredLabel):
    title = 'error_raised_by'
    id = '01a21d4a-22d9-7899-a577-da30e743ecf2'
    labels = ()

    @classmethod
    def Overview(cls) -> str:
        return 'This Error type is a possible result of the processing Type.'
