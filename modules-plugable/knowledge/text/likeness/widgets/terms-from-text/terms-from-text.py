#!/usr/bin/env python3
# For license and copyright information please see the LEGAL file in the code repository
from __future__ import annotations
from importlib import import_module


class NoTerms(ValueError):
    pass


_fold = import_module('modules.knowledge.text.services.fold-text.fold-text')
_lex = import_module('modules.computer.lexer.services.lex-source.lex-source')


class TermsFromText:

    def __init__(self, model, intern) -> None:
        self._model = model
        self._intern = intern

    def from_text(self, text: str) -> list:
        folded = _fold.fold(text)
        units = _lex.do(self._model, folded)
        terms = []
        seen: set[str] = set()
        for unit in units:
            term = self._intern.intern(unit['surface'])
            if term.id not in seen:
                seen.add(term.id)
                terms.append(term)
        if not terms:
            raise NoTerms('text')
        return terms

    # Transitional alias for callers not yet repointed.
    def to_labels(self, text: str) -> list:
        return self.from_text(text)
