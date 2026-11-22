#!/usr/bin/env python3
# For license and copyright information please see the LEGAL file in the code repository
from __future__ import annotations
from modules.knowledge.label.primitive.declared_label import DeclaredLabel


class Label_Classifies(DeclaredLabel):
    title = 'classifies'
    id = '01a201f3-10d4-7a43-8ad6-86db9a768bf5'
    labels = ()

    @classmethod
    def Overview(cls) -> str:
        return 'The reverse of type_is: from a Type to each node Identifier stored under it.'
