#!/usr/bin/env python3
# For license and copyright information please see the LEGAL file in the code repository
from __future__ import annotations
import uuid
from dataclasses import dataclass


@dataclass(frozen=True)
class Term:
    surface: str
    id: str


class EmptySurface(ValueError):
    pass


class Intern:

    def __init__(self) -> None:
        self._by_surface: dict[str, Term] = {}

    def intern(self, surface: str) -> Term:
        if not surface:
            raise EmptySurface('surface')
        found = self._by_surface.get(surface)
        if found is not None:
            return found
        term = Term(surface=surface, id=str(uuid.uuid5(uuid.NAMESPACE_URL, 'memar:term-intern:' + surface)))
        self._by_surface[surface] = term
        return term
