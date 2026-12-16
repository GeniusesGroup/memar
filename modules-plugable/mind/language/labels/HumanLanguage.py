#!/usr/bin/env python3
# For license and copyright information please see the LEGAL file in the code repository
from __future__ import annotations

from modules.knowledge.label.primitive.declared_label import DeclaredLabel


class Label_Human_Language(DeclaredLabel):
    title = 'Human_Language'
    id = '20261216-T092018.750087400Z-FAC2379613504467'
    labels = ()

    @classmethod
    def Overview(cls) -> str:
        return "A language sustained and used by people in social communication, across spoken, signed or written forms."

