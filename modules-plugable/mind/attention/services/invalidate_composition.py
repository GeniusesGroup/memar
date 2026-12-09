#!/usr/bin/env python3
# For license and copyright information please see the LEGAL file in the code repository
from __future__ import annotations
from importlib import import_module
_m_comp = import_module('modules-plugable.mind.attention.protocol.composition')
CompositionStore = _m_comp.CompositionStore
DEFAULT_STORE = _m_comp.DEFAULT_STORE

class InvalidateComposition:

    def __init__(self, store: CompositionStore | None=None) -> None:
        self.store = store or DEFAULT_STORE

    def invalidate_by_mark(self, mark: bytes) -> tuple[int, str | None]:
        if not isinstance(mark, (bytes, bytearray)) or len(mark) != 32:
            return (0, 'normative mark must be 32 bytes')
        return (self.store.invalidate_by_mark(bytes(mark)), None)
