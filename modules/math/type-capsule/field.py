# For license and copyright information please see the LEGAL file in the code repository
from __future__ import annotations
from typing import Iterable


class LimitToUseBy:

    def __init__(self, allowed_types: Iterable[str] = ()) -> None:
        self._allowed_types = tuple(allowed_types)

    def allowed_types(self) -> tuple[str, ...]:
        return self._allowed_types


class ImmediateComposer:
    pass


class Unrestricted:
    pass
