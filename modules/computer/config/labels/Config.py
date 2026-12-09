#!/usr/bin/env python3
# For license and copyright information please see the LEGAL file in the code repository
from __future__ import annotations
from modules.knowledge.label.primitive.declared_label import DeclaredLabel


class Label_Config(DeclaredLabel):
    title = 'config'
    id = '20261209-T112226.629300000Z-CAC583FFA5010205'
    labels = ()

    @classmethod
    def Overview(cls) -> str:
        return 'Marks content units that declare compile-time configuration types bound into an immutable artifact.'
