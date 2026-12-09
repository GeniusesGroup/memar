#!/usr/bin/env python3
# For license and copyright information please see the LEGAL file in the code repository
from __future__ import annotations
from modules.knowledge.label.primitive.declared_label import DeclaredLabel


class Label_Error(DeclaredLabel):
    title = 'error'
    id = '20261209-T112226.629300001Z-42BF667E8F0F2939'
    labels = ()

    @classmethod
    def Overview(cls) -> str:
        return 'Marks content units that declare a single Error type of a module.'
