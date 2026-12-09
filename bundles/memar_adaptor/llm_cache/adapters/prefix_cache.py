#!/usr/bin/env python3
# For license and copyright information please see the LEGAL file in the code repository
from __future__ import annotations
from importlib import import_module
_m_comp = import_module('modules-plugable.mind.attention.protocol.composition')
CompositionVersion = _m_comp.CompositionVersion

class MemoryPrefixCache:

    def __init__(self) -> None:
        self._by_version: dict[bytes, bytes] = {}

    def get_prefix(self, version: CompositionVersion) -> tuple[bytes, bool, str | None]:
        found = self._by_version.get(version.digest)
        if found is None:
            return (b'', False, None)
        return (found, True, None)

    def put_prefix(self, version: CompositionVersion, prefix: bytes) -> str | None:
        self._by_version[version.digest] = bytes(prefix)
        return None
