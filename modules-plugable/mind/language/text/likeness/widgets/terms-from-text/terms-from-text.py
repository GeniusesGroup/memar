#!/usr/bin/env python3
# For license and copyright information please see the LEGAL file in the code repository
from __future__ import annotations
from importlib import import_module


class NoTerms(ValueError):
    pass


_fold = import_module('modules.mind.language.text.services.fold-text.fold-text')


def _paired_script(ch: str) -> bool:
    return any(first <= ord(ch) <= last for first, last in (
        (0x4E00, 0x9FFF), (0x3400, 0x4DBF), (0x3040, 0x30FF),
        (0x0E00, 0x0E7F), (0x0E80, 0x0EFF), (0x1780, 0x17FF),
        (0x1000, 0x109F),
    ))


def _surfaces(source: str):
    i = 0
    while i < len(source):
        if _paired_script(source[i]):
            j = i + 1
            while j < len(source) and _paired_script(source[j]):
                j += 1
            for k in range(i, j - 1):
                yield source[k:k + 2]
            i = j
        elif source[i].isalnum():
            j = i + 1
            while j < len(source) and source[j].isalnum():
                j += 1
            if 2 <= j - i <= 40:
                yield source[i:j]
            i = j
        else:
            i += 1


class TermsFromText:

    def __init__(self, intern) -> None:
        self._intern = intern

    def from_text(self, text: str) -> list:
        folded = _fold.fold(text)
        terms = []
        seen: set[str] = set()
        for surface in _surfaces(folded):
            term = self._intern.intern(surface)
            if term.id not in seen:
                seen.add(term.id)
                terms.append(term)
        if not terms:
            raise NoTerms('text')
        return terms
