#!/usr/bin/env python3
# For license and copyright information please see the LEGAL file in the code repository
from __future__ import annotations
from dataclasses import dataclass
import hashlib
from importlib import import_module
import struct
from typing import Any

_store = import_module('modules.computer.memory.store.protocol.store')
_identifier = import_module('modules.identity.identifier.spelling')
ABSENT = _store.ABSENT
Committed = _store.Committed
Conflict = _store.Conflict
Found = _store.Found
Refused = _store.Refused
Unavailable = _store.Unavailable

_RESERVED = b'\x00memar/'
_RESERVED_UPPER = _RESERVED[:-1] + bytes([_RESERVED[-1] + 1])
_STORE_IDENTIFIER = _RESERVED + b'store-identifier/v1'
_GRAPH_REVISION = _RESERVED + b'graph-catalog/revision/v1'
_GRAPH_PREFIX = _RESERVED + b'graph-catalog/graphs/v1/'
_CURSOR_MAGIC = b'SGC1'
_CURSOR_BODY = struct.Struct('>4s16sQH16s')
_CURSOR_CHECKSUM_LENGTH = 16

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

class CatalogLimitInvalid(CatalogError):
    pass

class CatalogStale(CatalogError):
    pass

class CatalogUnavailable(CatalogError):
    pass

class CatalogMalformed(CatalogError):
    pass

@dataclass(frozen=True)
class CatalogPage:
    graph_identifiers: tuple[bytes, ...]
    revision: bytes
    next_cursor: bytes | None

class Store_Catalog:
    """A Store view that assigns its identity and owns its Graph membership catalog."""

    def __init__(self, store: Any) -> None:
        parameters = getattr(store, 'parameters', None)
        if parameters is None or parameters.address_length is not None or parameters.dense:
            raise CatalogUnavailable('the catalog requires a sparse Store with addresses of any length')
        if not parameters.compare_and_write:
            raise CatalogUnavailable('the catalog requires compare-and-write')
        self._store = store
        self.parameters = store.parameters
        self.limits = store.limits
        self.capabilities = store.capabilities
        identity = getattr(store, 'get_store_identifier', None)
        self._identifier = identity() if callable(identity) else self._ensure_store_identifier()
        if type(self._identifier) is not bytes or len(self._identifier) != 16:
            raise CatalogMalformed('Store_Identifier must be 16 bytes')

    def __getattr__(self, name: str) -> Any:
        return getattr(self._store, name)

    def get_store_identifier(self) -> bytes:
        return self._identifier

    @staticmethod
    def _is_reserved(address: bytes) -> bool:
        return type(address) is bytes and address.startswith(_RESERVED)

    def get(self, addresses):
        if any(self._is_reserved(address) for address in addresses):
            return Refused(_store.Refusal.MALFORMED, 'the address is reserved for Store metadata')
        return self._store.get(addresses)

    def list(self, from_: bytes | None=None, to: bytes | None=None, after: bytes | None=None, limit: int | None=None, descending: bool=False):
        if limit is not None and (isinstance(limit, bool) or not isinstance(limit, int) or limit < 1):
            return self._store.list(from_, to, after, limit, descending)
        if any(value is not None and type(value) is not bytes for value in (from_, to, after)) or (from_ is not None and to is not None and from_ > to):
            return self._store.list(from_, to, after, limit, descending)
        ranges = []
        first_to = _RESERVED if to is None or to > _RESERVED else to
        if from_ is None or from_ < first_to:
            ranges.append((from_, first_to))
        second_from = _RESERVED_UPPER if from_ is None or from_ < _RESERVED_UPPER else from_
        if to is None or second_from < to:
            ranges.append((second_from, to))
        gathered = []
        fetch_limit = None if limit is None else limit + 1
        for lower, upper in ranges:
            answer = self._store.list(lower, upper, after, fetch_limit, descending)
            if isinstance(answer, (Refused, Unavailable)):
                return answer
            gathered.extend(answer)
        ordered = sorted(gathered, reverse=descending)
        return tuple(ordered if limit is None else ordered[:limit])

    def batch(self, expect, write):
        if any(self._is_reserved(address) for address, _ in tuple(expect) + tuple(write)):
            return Refused(_store.Refusal.MALFORMED, 'the address is reserved for Store metadata')
        return self._store.batch(expect, write)

    def changes(self, since: bytes):
        answer = self._store.changes(since)
        if isinstance(answer, tuple):
            return tuple(address for address in answer if not self._is_reserved(address))
        return answer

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
            raise CatalogUnavailable(f'Store could not commit catalog metadata: {answer!r}')
        raise CatalogUnavailable(f'Store returned an unknown batch result: {answer!r}')

    def _ensure_store_identifier(self) -> bytes:
        for _ in range(128):
            value = self._get(_STORE_IDENTIFIER)
            if value is not None:
                if len(value) != 16:
                    raise CatalogMalformed('the reserved Store_Identifier address has a value other than 16 bytes')
                return value
            candidate = _identifier.fresh()
            if self._write_once(_STORE_IDENTIFIER, None, candidate):
                return candidate
        raise CatalogUnavailable('Store_Identifier assignment exceeded its compare-and-write retry budget')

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
        if _store.Capability.ATOMIC_BATCH not in self.capabilities:
            raise CatalogUnavailable('Graph registration requires atomic batches')
        address = _GRAPH_PREFIX + graph_identifier
        for _ in range(128):
            existing = self._get(address)
            if existing is not None:
                if existing != b'\x01':
                    raise CatalogMalformed('a reserved Graph catalog address has an invalid marker')
                return self._revision().to_bytes(8, 'big')
            revision_value = self._get(_GRAPH_REVISION)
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

    @staticmethod
    def _cursor(store_identifier: bytes, revision: int, limit: int, last_identifier: bytes) -> bytes:
        body = _CURSOR_BODY.pack(_CURSOR_MAGIC, store_identifier, revision, limit, last_identifier)
        return body + hashlib.sha256(body).digest()[:_CURSOR_CHECKSUM_LENGTH]

    @staticmethod
    def _read_cursor(cursor: bytes) -> tuple[bytes, int, int, bytes]:
        if type(cursor) is not bytes or len(cursor) != _CURSOR_BODY.size + _CURSOR_CHECKSUM_LENGTH:
            raise CatalogStale('the continuation cursor is malformed')
        body, checksum = cursor[:-_CURSOR_CHECKSUM_LENGTH], cursor[-_CURSOR_CHECKSUM_LENGTH:]
        if hashlib.sha256(body).digest()[:_CURSOR_CHECKSUM_LENGTH] != checksum:
            raise CatalogStale('the continuation cursor is malformed')
        magic, store_identifier, revision, limit, last_identifier = _CURSOR_BODY.unpack(body)
        if magic != _CURSOR_MAGIC:
            raise CatalogStale('the continuation cursor is malformed')
        return store_identifier, revision, limit, last_identifier

    def list_graphs_by_store(self, store_identifier: bytes, limit: int, cursor: bytes | None=None) -> CatalogPage:
        if type(limit) is not int or not 1 <= limit <= 256:
            raise CatalogLimitInvalid('the Graph catalog page limit must be between 1 and 256')
        if type(store_identifier) is not bytes or len(store_identifier) != 16 or store_identifier != self._identifier:
            raise CatalogStale('the requested Store_Identifier is not this Store')
        last_identifier = None
        if cursor is not None:
            cursor_store, cursor_revision, cursor_limit, last_identifier = self._read_cursor(cursor)
            if cursor_store != self._identifier or cursor_limit != limit:
                raise CatalogStale('the continuation cursor belongs to another Store or listing query')
        before = self._revision()
        if cursor is not None and cursor_revision != before:
            raise CatalogStale('the Graph catalog changed after this continuation cursor was issued')
        prefix = _GRAPH_PREFIX
        after = None if last_identifier is None else prefix + last_identifier
        addresses = self._store.list(from_=prefix, to=_GRAPH_PREFIX_UPPER, after=after, limit=limit + 1)
        if isinstance(addresses, (Refused, Unavailable)):
            raise CatalogUnavailable(f'Store cannot list Graph catalog addresses: {addresses!r}')
        if not isinstance(addresses, tuple) or any(not address.startswith(prefix) or len(address) != len(prefix) + 16 for address in addresses):
            raise CatalogMalformed('Store returned a malformed Graph catalog address')
        after_revision = self._revision()
        if before != after_revision:
            raise CatalogStale('the Graph catalog changed while assembling this page')
        has_more = len(addresses) > limit
        page_addresses = addresses[:limit]
        identifiers = tuple(address[len(prefix):] for address in page_addresses)
        next_cursor = self._cursor(self._identifier, before, limit, identifiers[-1]) if has_more else None
        return CatalogPage(identifiers, before.to_bytes(8, 'big'), next_cursor)

