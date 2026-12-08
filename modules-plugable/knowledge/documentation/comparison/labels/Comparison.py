#!/usr/bin/env python3
# For license and copyright information please see the LEGAL file in the code repository
from __future__ import annotations
from modules.knowledge.label.primitive.declared_label import DeclaredLabel
from modules.knowledge.content.labels.Topic import Label_Topic

class Label_Comparison(DeclaredLabel):
    title = 'comparison'
    id = '20260215-T055950.394002845Z-8DF02AA1256D667B'
    labels = (Label_Topic,)

    @classmethod
    def Overview(cls) -> str:
        return 'A task whose work is a fair-comparison essay under the Comparison facet.'
