#!/usr/bin/env python3
# For license and copyright information please see the LEGAL file in the code repository
from __future__ import annotations

from importlib import import_module
from modules.knowledge.label.primitive.declared_label import DeclaredLabel

Label_Programming_Language = import_module(
    'modules-plugable.mind.language.labels.ProgrammingLanguage'
).Label_Programming_Language


class Label_Khayyam_Language(DeclaredLabel):
    title = 'Khayyam_Language'
    id = '20261216-T111804.935101400Z-3303C4C8B6BA4C19'
    labels = (Label_Programming_Language,)

    @classmethod
    def Overview(cls) -> str:
        return 'The Khayyam programming language for expressing named Type declarations and relations.'
