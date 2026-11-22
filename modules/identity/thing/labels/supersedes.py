#!/usr/bin/env python3
# For license and copyright information please see the LEGAL file in the code repository
from __future__ import annotations
from modules.knowledge.label.primitive.declared_label import DeclaredLabel


class Label_Supersedes(DeclaredLabel):
    title = 'supersedes'
    id = '01a201f3-10d4-7309-98c0-a6bbb050ca63'
    labels = ()

    @classmethod
    def Overview(cls) -> str:
        return 'The TypeUUID of the supersedes edge: this thing takes the place of that thing.'
