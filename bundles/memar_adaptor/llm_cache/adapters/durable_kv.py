#!/usr/bin/env python3
# For license and copyright information please see the LEGAL file in the code repository
from __future__ import annotations
from importlib import import_module
from pathlib import Path
_m_comp = import_module('modules-plugable.mind.attention.protocol.composition')
CompositionVersion = _m_comp.CompositionVersion

class MemoryDurableKV:

    def __init__(self) -> None:
        self._by_version: dict[bytes, bytes] = {}

    def get_bytes(self, version: CompositionVersion) -> tuple[bytes, bool, str | None]:
        found = self._by_version.get(version.digest)
        if found is None:
            return (b'', False, None)
        return (found, True, None)

    def put_bytes(self, version: CompositionVersion, value: bytes) -> str | None:
        self._by_version[version.digest] = bytes(value)
        return None

class FileDurableKV:

    def __init__(self, folder: Path) -> None:
        self.folder = Path(folder)
        self.folder.mkdir(parents=True, exist_ok=True)

    def _path(self, version: CompositionVersion) -> Path:
        return self.folder / version.hex()

    def get_bytes(self, version: CompositionVersion) -> tuple[bytes, bool, str | None]:
        path = self._path(version)
        if not path.is_file():
            return (b'', False, None)
        return (path.read_bytes(), True, None)

    def put_bytes(self, version: CompositionVersion, value: bytes) -> str | None:
        self._path(version).write_bytes(bytes(value))
        return None
