#!/usr/bin/env python3
# For license and copyright information please see the LEGAL file in the code repository
from __future__ import annotations

from modules.knowledge.label.primitive.declared_label import DeclaredLabel


class Label_Music_Language(DeclaredLabel):
    title = 'Music_Language'
    id = '20261216-T092018.750087400Z-54B1B9D411F64231'
    labels = ()

    @classmethod
    def Overview(cls) -> str:
        return "A language of musical expression governed by shared conventions for forming and interpreting musical structures."

