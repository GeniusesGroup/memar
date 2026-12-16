#!/usr/bin/env python3
# For license and copyright information please see the LEGAL file in the code repository
from __future__ import annotations

from modules.process.scheduler.primitive.invocation import service_invocation
from modules.process.scheduler.primitive.weight import Weight_Normal
from dataclasses import dataclass
import hashlib
import struct
from importlib import import_module
from typing import Any, Protocol

Graph_Error = import_module('modules.math.graph.graph').Graph_Error
_CURSOR = struct.Struct('>4s32s32s32s16s')
_MAGIC = b'GLG1'


class Graph_Identity_Set(Protocol):
    def source_identifier(self) -> bytes: ...
    def revision(self) -> bytes: ...
    def identifiers_after(self, last: bytes | None, count: int) -> tuple[bytes, ...]: ...


@dataclass(frozen=True)
class List_Graphs_Request:
    limit: int
    cursor: bytes | None = None

    def GetLimit(self) -> int:
        return self.limit

    def GetCursor(self) -> tuple[bytes | None, bool]:
        return self.cursor, self.cursor is not None


@dataclass(frozen=True)
class List_Graphs_Response:
    graph_identifiers: tuple[bytes, ...]
    next_cursor: bytes | None

    def GetGraphIdentifiers(self) -> tuple[bytes, ...]:
        return self.graph_identifiers

    def GetNextCursor(self) -> tuple[bytes | None, bool]:
        return self.next_cursor, self.next_cursor is not None


class List_Graphs_Handler_Error(Exception):
    def __init__(self, reason: Graph_Error) -> None:
        super().__init__(str(reason))
        self.reason = reason


def _digest(value: bytes) -> bytes:
    if type(value) is not bytes or not value:
        raise Graph_Error('QueryUnavailable', 'the bound identity source has no stable identity or revision')
    return hashlib.sha256(value).digest()


def _cursor(scope: bytes, source: bytes, revision: bytes, last: bytes) -> bytes:
    body = _CURSOR.pack(_MAGIC, scope, source, revision, last)
    return body + hashlib.sha256(body).digest()[:16]


def _last(cursor: bytes, scope: bytes, source: bytes, revision: bytes) -> bytes:
    if type(cursor) is not bytes or len(cursor) != _CURSOR.size + 16:
        raise Graph_Error('QueryStale', 'malformed Graph listing cursor')
    body, checksum = cursor[:-16], cursor[-16:]
    magic, old_scope, old_source, old_revision, last = _CURSOR.unpack(body)
    if (magic != _MAGIC or hashlib.sha256(body).digest()[:16] != checksum
            or (old_scope, old_source, old_revision) != (scope, source, revision)):
        raise Graph_Error('QueryStale', 'the Graph listing cursor no longer matches this invocation')
    return last


class List_Graphs:
    """Lists the identity set authorized and bound by application composition."""

    def __init__(self, identities: Graph_Identity_Set | None = None, scope: bytes | None = None) -> None:
        self.identities = identities
        self.scope = scope

    def summary(self) -> str:
        return 'List Graphs'

    def GetWeight(self):
        return Weight_Normal

    @service_invocation
    def Invoke(self, request: List_Graphs_Request) -> tuple[List_Graphs_Response | None, Exception | None]:
        try:
            limit = request.GetLimit()
            if type(limit) is not int or not 1 <= limit <= 256:
                raise Graph_Error('QueryLimitInvalid', 'the Graph listing limit must be between 1 and 256')
            if self.identities is None or self.scope is None:
                raise Graph_Error('QueryUnavailable', 'no authorized Graph identity set is bound')
            scope = _digest(self.scope)
            source = _digest(self.identities.source_identifier())
            revision = _digest(self.identities.revision())
            cursor, given = request.GetCursor()
            last = _last(cursor, scope, source, revision) if given else None
            ids = self.identities.identifiers_after(last, limit + 1)
            if (type(ids) is not tuple or len(ids) > limit + 1
                    or any(type(value) is not bytes or len(value) != 16 for value in ids)
                    or any(left >= right for left, right in zip(ids, ids[1:]))
                    or (last is not None and ids and ids[0] <= last)):
                raise Graph_Error('QueryUnavailable', 'the bound identity set is incomplete or unordered')
            if (source != _digest(self.identities.source_identifier())
                    or revision != _digest(self.identities.revision())):
                raise Graph_Error('QueryStale', 'the Graph identity set changed while listing')
            page = ids[:limit]
            following = _cursor(scope, source, revision, page[-1]) if len(ids) > limit else None
            return List_Graphs_Response(page, following), None
        except Graph_Error as error:
            reason = error if error.code in {'QueryLimitInvalid', 'QueryStale', 'QueryUnavailable'} else Graph_Error('QueryUnavailable', error.detail)
        except Exception as error:
            reason = Graph_Error('QueryUnavailable', str(error))
        return None, List_Graphs_Handler_Error(reason)

    def HandleIncoming(self, socket: Any, request: List_Graphs_Request) -> tuple[List_Graphs_Response | None, Exception | None]:
        del socket
        return self.Invoke(request)
