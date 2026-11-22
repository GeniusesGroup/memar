#!/usr/bin/env python3
# For license and copyright information please see the LEGAL file in the code repository
from __future__ import annotations
from typing import Callable, Protocol
from modules.knowledge.label.primitive.label import Labels
Make = Callable[[Labels], Labels | None]

class LabelStore(Protocol):
    def get(self, thing: object) -> Labels: ...

    def put(self, thing: object, labels: Labels) -> None: ...

    def edit(self, thing: object, make: Make) -> None: ...
