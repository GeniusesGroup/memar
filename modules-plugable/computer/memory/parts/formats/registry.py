#!/usr/bin/env python3
# For license and copyright information please see the LEGAL file in the code repository
from __future__ import annotations
from importlib import import_module
from typing import Callable, Protocol

class Memory_Parts_Format(Protocol):

    def get_name(self) -> str:
        ...

    def pack(self, parts: dict[bytes, bytes]) -> tuple[bytes, dict[bytes, bytes]]:
        ...

    def unpack(self, body: bytes) -> dict[bytes, bytes] | None:
        ...

_FACTORIES: dict[str, Callable[[], Memory_Parts_Format]] = {}

class UnknownFormat(LookupError):
    pass

def register(name: str, factory: Callable[[], Memory_Parts_Format]) -> None:
    _FACTORIES[name] = factory

def resolve(name: str) -> Memory_Parts_Format:
    factory = _FACTORIES.get(name)
    if factory is None:
        raise UnknownFormat(name)
    return factory()

def registered_names() -> frozenset[str]:
    return frozenset(_FACTORIES)

def _load_builtins() -> None:
    if _FACTORIES:
        return
    json_mod = import_module('modules-plugable.computer.memory.parts.formats.json.format')
    yaml_mod = import_module('modules-plugable.computer.memory.parts.formats.yaml.format')
    register(json_mod.JSON_Memory_Parts_Format().get_name(), json_mod.JSON_Memory_Parts_Format)
    register(yaml_mod.YAML_Memory_Parts_Format().get_name(), yaml_mod.YAML_Memory_Parts_Format)

_load_builtins()
