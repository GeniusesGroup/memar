#!/usr/bin/env python3
# For license and copyright information please see the LEGAL file in the code repository
from __future__ import annotations

from importlib import import_module
from modules.knowledge.label.primitive.declared_label import DeclaredLabel

Label_Programming_Language = import_module(
    'modules-plugable.mind.language.labels.ProgrammingLanguage'
).Label_Programming_Language


class Label_Python_Language(DeclaredLabel):
    title = 'Python_Language'
    id = '20261216-T111805.000000000Z-9EF56903473F43AE'
    labels = (Label_Programming_Language,)

    @classmethod
    def Overview(cls) -> str:
        return 'The Python programming language, as specified by its language reference.'
