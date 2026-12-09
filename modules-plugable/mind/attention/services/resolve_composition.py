#!/usr/bin/env python3
# For license and copyright information please see the LEGAL file in the code repository
from __future__ import annotations
from importlib import import_module
_m_comp = import_module('modules-plugable.mind.attention.protocol.composition')
CompositionStore = _m_comp.CompositionStore
CompositionVersion = _m_comp.CompositionVersion
OrderedComposition = _m_comp.OrderedComposition
DEFAULT_STORE = _m_comp.DEFAULT_STORE

class ResolveComposition:

    def __init__(self, store: CompositionStore | None=None) -> None:
        self.store = store or DEFAULT_STORE

    def resolve(self, version: CompositionVersion) -> tuple[OrderedComposition | None, str | None]:
        return self.store.get(version)
