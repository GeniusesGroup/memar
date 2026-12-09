#!/usr/bin/env python3
# For license and copyright information please see the LEGAL file in the code repository
from __future__ import annotations
import hashlib
from importlib import import_module
from pathlib import Path
_m_entity = import_module('modules.knowledge.content.primitive.addressable_entity')
AddressableEntity = _m_entity.AddressableEntity
PathLocatorRefused = _m_entity.PathLocatorRefused
LAYER_STABLE = 'stable'
LAYER_SESSION = 'session'
LAYER_EVENT = 'event'
LAYERS = (LAYER_STABLE, LAYER_SESSION, LAYER_EVENT)

class CompositionEntry:
    __slots__ = ('locator', 'layer', 'mark')

    def __init__(self, locator, layer: str, mark: bytes) -> None:
        if isinstance(locator, Path) or not isinstance(locator, AddressableEntity):
            raise PathLocatorRefused('a filesystem Path does not conform as Addressable_Entity')
        if layer not in LAYERS:
            raise ValueError(f'unknown context layer: {layer!r}')
        if not isinstance(mark, (bytes, bytearray)) or len(mark) != 32:
            raise ValueError('normative mark must be 32 bytes')
        self.locator = locator
        self.layer = layer
        self.mark = bytes(mark)

    def entry_bytes(self) -> bytes:
        return self.locator.locator_bytes() + self.layer.encode('utf-8') + self.mark

class OrderedComposition:
    __slots__ = ('entries',)

    def __init__(self, entries: list[CompositionEntry]) -> None:
        self.entries = list(entries)

    def entry_count(self) -> int:
        return len(self.entries)

    def entry_at(self, position: int) -> CompositionEntry:
        return self.entries[position]

class CompositionVersion:
    __slots__ = ('digest',)

    def __init__(self, digest: bytes) -> None:
        if len(digest) != 32:
            raise ValueError('composition version must be 32 bytes')
        self.digest = bytes(digest)

    @classmethod
    def of(cls, composition: OrderedComposition) -> CompositionVersion:
        hasher = hashlib.sha256()
        for entry in composition.entries:
            hasher.update(entry.entry_bytes())
        return cls(hasher.digest())

    def __eq__(self, other: object) -> bool:
        return isinstance(other, CompositionVersion) and self.digest == other.digest

    def __hash__(self) -> int:
        return hash(self.digest)

    def hex(self) -> str:
        return self.digest.hex()

class TakeupBinding:
    __slots__ = ('principal', 'version', 'event', 'event_present')

    def __init__(self, principal: str, version: CompositionVersion, event: AddressableEntity | None=None, event_present: bool=False) -> None:
        self.principal = principal
        self.version = version
        self.event = event
        self.event_present = event_present and event is not None

class CompositionStore:
    """Durable composition state in one place until a memory/record adapter binds."""

    def __init__(self) -> None:
        self._by_version: dict[bytes, OrderedComposition] = {}
        self._invalid: set[bytes] = set()
        self._bindings: list[TakeupBinding] = []

    def put(self, composition: OrderedComposition) -> CompositionVersion:
        version = CompositionVersion.of(composition)
        self._by_version[version.digest] = OrderedComposition(list(composition.entries))
        self._invalid.discard(version.digest)
        return version

    def get(self, version: CompositionVersion) -> tuple[OrderedComposition | None, str | None]:
        if version.digest in self._invalid:
            return (None, 'composition version invalidated')
        found = self._by_version.get(version.digest)
        if found is None:
            return (None, 'composition version unknown')
        return (OrderedComposition(list(found.entries)), None)

    def known(self, version: CompositionVersion) -> bool:
        return version.digest in self._by_version and version.digest not in self._invalid

    def remember_binding(self, binding: TakeupBinding) -> None:
        self._bindings.append(binding)

    def invalidate_by_mark(self, mark: bytes) -> int:
        mark = bytes(mark)
        count = 0
        for digest, composition in list(self._by_version.items()):
            if digest in self._invalid:
                continue
            if any((entry.mark == mark for entry in composition.entries)):
                self._invalid.add(digest)
                count += 1
        return count

DEFAULT_STORE = CompositionStore()
