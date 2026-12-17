#!/usr/bin/env python3
# For license and copyright information please see the LEGAL file in the code repository
from __future__ import annotations
from importlib import import_module
from typing import Any

_store = import_module('modules.math.graph._entries')
_identifier = import_module('modules.identity.identifier.spelling')
ABSENT = _store.ABSENT
Committed = _store.Committed
Conflict = _store.Conflict
Found = _store.Found
Refused = _store.Refused
Unavailable = _store.Unavailable

_RESERVED = b'\x00memar/'
_SOURCE_IDENTIFIER = _RESERVED + b'store-identifier/v1'
_GRAPH_REVISION = _RESERVED + b'graph-catalog/revision/v1'
_GRAPH_PREFIX = _RESERVED + b'graph-catalog/graphs/v1/'

def _prefix_successor(prefix: bytes) -> bytes:
    value = bytearray(prefix)
    for index in range(len(value) - 1, -1, -1):
        if value[index] != 0xff:
            value[index] += 1
            return bytes(value[:index + 1])
    raise ValueError('address prefix has no finite upper bound')

_GRAPH_PREFIX_UPPER = _prefix_successor(_GRAPH_PREFIX)

class CatalogError(Exception):
    pass

class CatalogUnavailable(CatalogError):
    pass

class CatalogMalformed(CatalogError):
    pass

class Graph_Catalog:
    """Graph membership stored in a composition-bound identity set."""

    def __init__(self, store: Any) -> None:
        if not isinstance(store, _store.Graph_Entries):
            raise CatalogUnavailable('the Graph catalog requires a bound Graph persistence')
        self._store = store
        self._identifier = self._ensure_source_identifier()
        if type(self._identifier) is not bytes or len(self._identifier) != 16:
            raise CatalogMalformed('the bound Graph catalog source identifier must be 16 bytes')

    @classmethod
    def from_engine(cls, engine: Any) -> Graph_Catalog:
        return cls(_store.Graph_Entries(engine, _RESERVED))

    def _get(self, address: bytes) -> bytes | None:
        answer = self._store.get((address,))
        if isinstance(answer, (Refused, Unavailable)):
            raise CatalogUnavailable(f'Store could not read catalog address: {answer!r}')
        item = answer[0]
        if isinstance(item, Found):
            return item.value
        if isinstance(item, _store.Absent):
            return None
        raise CatalogUnavailable(f'Store returned an unknown read result: {item!r}')

    def _write_once(self, address: bytes, expected: bytes | None, value: bytes) -> bool:
        expectation = ABSENT if expected is None else _store.token(expected)
        answer = self._store.batch(((address, expectation),), ((address, value),))
        if isinstance(answer, Committed):
            return True
        if isinstance(answer, Conflict):
            return False
        if isinstance(answer, (Refused, Unavailable)):
            raise CatalogUnavailable(f'Store could not commit bound metadata: {answer!r}')
        raise CatalogUnavailable(f'Store returned an unknown batch result: {answer!r}')

    def _ensure_source_identifier(self) -> bytes:
        for _ in range(128):
            value = self._get(_SOURCE_IDENTIFIER)
            if value is not None:
                if len(value) != 16:
                    raise CatalogMalformed('the reserved catalog source identifier has a value other than 16 bytes')
                return value
            candidate = _identifier.fresh()
            if self._write_once(_SOURCE_IDENTIFIER, None, candidate):
                return candidate
        raise CatalogUnavailable('Graph catalog source assignment exceeded its compare-and-write retry budget')

    def source_identifier(self) -> bytes:
        return self._identifier

    def revision(self) -> bytes:
        return self._revision().to_bytes(8, 'big')

    def identifiers_after(self, last: bytes | None, count: int) -> tuple[bytes, ...]:
        after = None if last is None else _GRAPH_PREFIX + last
        addresses = self._store.list(from_=_GRAPH_PREFIX, to=_GRAPH_PREFIX_UPPER, after=after, limit=count)
        if isinstance(addresses, (Refused, Unavailable)):
            raise CatalogUnavailable(f'Store cannot list Graph catalog addresses: {addresses!r}')
        if not isinstance(addresses, tuple) or any(
            type(address) is not bytes or not address.startswith(_GRAPH_PREFIX) or len(address) != len(_GRAPH_PREFIX) + 16
            for address in addresses
        ):
            raise CatalogMalformed('Store returned a malformed Graph catalog address')
        return tuple(address[len(_GRAPH_PREFIX):] for address in addresses)

    def _revision(self) -> int:
        value = self._get(_GRAPH_REVISION)
        if value is None:
            return 0
        if len(value) != 8:
            raise CatalogMalformed('the reserved Graph catalog revision is not eight bytes')
        return int.from_bytes(value, 'big')

    @staticmethod
    def _check_graph_identifier(identifier: bytes) -> None:
        if type(identifier) is not bytes or len(identifier) != 16:
            raise CatalogMalformed('Graph_Identifier must be 16 bytes')

    def register_graph(self, graph_identifier: bytes) -> bytes:
        self._check_graph_identifier(graph_identifier)
        address = _GRAPH_PREFIX + graph_identifier
        for _ in range(128):
            existing = self._get(address)
            if existing is not None:
                if existing != b'\x01':
                    raise CatalogMalformed('a reserved Graph catalog address has an invalid marker')
                return self._revision().to_bytes(8, 'big')
            revision_value = self._get(_GRAPH_REVISION)
            if revision_value is not None and len(revision_value) != 8:
                raise CatalogMalformed('the reserved Graph catalog revision is not eight bytes')
            revision = int.from_bytes(revision_value, 'big') if revision_value is not None else 0
            if revision == (1 << 64) - 1:
                raise CatalogUnavailable('Graph catalog revision is exhausted')
            expected = [(_GRAPH_REVISION, ABSENT if revision_value is None else _store.token(revision_value))]
            expected.append((address, ABSENT))
            writes = ((address, b'\x01'), (_GRAPH_REVISION, (revision + 1).to_bytes(8, 'big')))
            answer = self._store.batch(expected, writes)
            if isinstance(answer, Committed):
                return (revision + 1).to_bytes(8, 'big')
            if isinstance(answer, Conflict):
                continue
            if isinstance(answer, (Refused, Unavailable)):
                raise CatalogUnavailable(f'Store cannot atomically register a Graph: {answer!r}')
            raise CatalogUnavailable(f'Store returned an unknown batch result: {answer!r}')
        raise CatalogUnavailable('Graph registration exceeded its compare-and-write retry budget')
