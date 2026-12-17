#!/usr/bin/env python3
# For license and copyright information please see the LEGAL file in the code repository
from __future__ import annotations

import os
import threading
from importlib import import_module
from types import MappingProxyType
from typing import Sequence


class _Snapshot:
    def __init__(self, memory, revision, values):
        self._memory = memory
        self.revision = revision
        self._values = MappingProxyType(values)

    def keys(self) -> tuple[bytes, ...]:
        return tuple(sorted(self._values))

    def get(self, keys: Sequence[bytes]) -> tuple[bytes | None, ...]:
        return tuple(self._values.get(key) for key in keys)


class _Memory:
    capabilities = frozenset({'atomic_batch'})

    def __init__(self):
        self._lock = threading.RLock()
        self._name = os.urandom(8)
        self._generation = 0
        self._values: dict[bytes, bytes] = {}

    def snapshot(self) -> _Snapshot:
        with self._lock:
            revision = self._name + self._generation.to_bytes(8, 'big')
            return _Snapshot(self, revision, dict(self._values))

    def commit(self, snapshot: _Snapshot, writes: Sequence[tuple[bytes, bytes]]) -> bool:
        if snapshot._memory is not self:
            raise ValueError('snapshot belongs to another volatile memory')
        pairs = tuple(writes)
        if not pairs or any(not isinstance(key, bytes) or not isinstance(value, bytes) for key, value in pairs):
            raise ValueError('a commit requires byte keys and values')
        if len({key for key, _ in pairs}) != len(pairs):
            raise ValueError('a commit writes a key twice')
        with self._lock:
            if snapshot.revision != self._name + self._generation.to_bytes(8, 'big'):
                return False
            self._values.update(pairs)
            self._generation += 1
            return True


class Volatile:
    """An in-process binding. Open handles share this instance's lifetime."""

    def __init__(self, memory=None):
        self._memory = memory if memory is not None else _Memory()

    def open(self) -> Volatile:
        return Volatile(self._memory)

    def open_record(self, needs=None):
        record = import_module('modules-plugable.computer.memory.record.record')
        return record.Record.from_engine(self._memory, needs)

    def open_legacy_graph(self, layout, identifier=None):
        graph = import_module('modules-plugable.math.graph.graph')
        return graph.Graph_Store.from_engine(self._memory, layout, identifier)

    def open_graph(self, identifier, runtime_bindings):
        graph = import_module('modules.math.graph.graph')
        if hasattr(identifier, 'Get__Graph_Identifier_Selection'):
            identifier, selected = identifier.Get__Graph_Identifier_Selection()
            if not selected:
                raise ValueError('a Graph identifier must be selected')
        opened = graph.Graph_Store.from_engine(self._memory, identifier, runtime_bindings)
        catalog = import_module('modules.math.graph.catalog')
        catalog.Graph_Catalog.from_engine(self._memory).register_graph(identifier)
        return opened

def is_volatile_graph(graph) -> bool:
    entries = getattr(graph, 'store', None)
    if hasattr(entries, 'store'):
        entries = entries.store
    return isinstance(getattr(entries, '_engine', None), _Memory)
