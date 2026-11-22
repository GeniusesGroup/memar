#!/usr/bin/env python3
# For license and copyright information please see the LEGAL file in the code repository
from __future__ import annotations
from modules.knowledge.label.primitive.declared_label import DeclaredLabel


class Label_Superseded_By(DeclaredLabel):
    title = 'superseded_by'
    id = '01a201f3-10d4-7199-9e6c-2e43172c25cc'
    labels = ()

    @classmethod
    def Overview(cls) -> str:
        return 'The reverse of supersedes: from the earlier thing to the one that took its place.'
