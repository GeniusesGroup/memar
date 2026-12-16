#!/usr/bin/env python3
# For license and copyright information please see the LEGAL file in the code repository
from __future__ import annotations

from modules.process.scheduler.primitive.invocation import service_invocation
from modules.process.scheduler.primitive.weight import Weight_Normal
from dataclasses import dataclass
import hashlib
import struct
import uuid
from typing import Any

_graph = __import__('modules.math.graph.graph', fromlist=['Graph_Error'])
Graph_Error = _graph.Graph_Error
_CLASSIFIES = uuid.UUID(
    __import__('modules.math.type.labels.classifies', fromlist=['Label_Classifies']).Label_Classifies.id
).bytes
_CURSOR_MAGIC = b'TIP1'
_CURSOR_HEADER = struct.Struct('>4s16sI')
_CURSOR_CHECKSUM_LENGTH = 16
_IDENTIFIER_LENGTH = 16
SERVICE_IDENTIFIER = '20261202-T081045.684101700Z-88901060284931D3'


@dataclass(frozen=True)
class List_Identifiers_By_Type_Is_Request:
    graph_identifier: bytes
    type_identifier: bytes
    limit: int
    cursor: bytes | None = None

    def GetGraphIdentifier(self) -> bytes:
        return self.graph_identifier

    def GetTypeIdentifier(self) -> bytes:
        return self.type_identifier

    def GetLimit(self) -> int:
        return self.limit

    def GetCursor(self) -> tuple[bytes | None, bool]:
        return self.cursor, self.cursor is not None


@dataclass(frozen=True)
class List_Identifiers_By_Type_Is_Response:
    identifiers: tuple[bytes, ...]
    next_cursor: bytes | None

    def GetIdentifiers(self) -> tuple[bytes, ...]:
        return self.identifiers

    def GetNextCursor(self) -> tuple[bytes | None, bool]:
        return self.next_cursor, self.next_cursor is not None


class Type_Identifier_Query_Error(Exception):
    code = 'QueryUnavailable'


class Type_Identifier_Query_Stale(Type_Identifier_Query_Error):
    code = 'QueryStale'


class Type_Identifier_Query_Limit_Invalid(Type_Identifier_Query_Error):
    code = 'QueryLimitInvalid'


class Type_Identifier_Query_Unavailable(Type_Identifier_Query_Error):
    code = 'QueryUnavailable'


class Type_Identifier_Query_Invalid(Type_Identifier_Query_Error):
    code = 'QueryInvalid'


class List_Identifiers_By_Type_Is_Handler_Error(Exception):

    def __init__(self, reason: Type_Identifier_Query_Error) -> None:
        super().__init__(str(reason))
        self.reason = reason
        self.code = reason.code


def _encode_cursor(type_identifier: bytes, graph_cursor: bytes) -> bytes:
    body = _CURSOR_HEADER.pack(_CURSOR_MAGIC, type_identifier, len(graph_cursor)) + graph_cursor
    return body + hashlib.sha256(body).digest()[:_CURSOR_CHECKSUM_LENGTH]


def _decode_cursor(cursor: bytes, type_identifier: bytes) -> bytes:
    if type(cursor) is not bytes or len(cursor) < _CURSOR_HEADER.size + _CURSOR_CHECKSUM_LENGTH:
        raise Type_Identifier_Query_Stale('cursor is malformed')
    magic, cursor_type, length = _CURSOR_HEADER.unpack(cursor[:_CURSOR_HEADER.size])
    end = _CURSOR_HEADER.size + length
    if (magic != _CURSOR_MAGIC or cursor_type != type_identifier or length == 0
            or len(cursor) != end + _CURSOR_CHECKSUM_LENGTH):
        raise Type_Identifier_Query_Stale('cursor belongs to another Type query or is malformed')
    body = cursor[:end]
    if hashlib.sha256(body).digest()[:_CURSOR_CHECKSUM_LENGTH] != cursor[end:]:
        raise Type_Identifier_Query_Stale('cursor checksum is invalid')
    return cursor[_CURSOR_HEADER.size:end]


class List_Identifiers_By_Type_Is:

    def __init__(self, graph: Any=None, graph_opener: Any=None) -> None:
        self.graph = graph
        self.graph_opener = graph_opener

    def GetServiceIdentifier(self):
        return SERVICE_IDENTIFIER

    def GetTypeIdentifier(self):
        return self.GetServiceIdentifier()

    def summary(self) -> str:
        return 'List Identifiers by Type_Is'

    def GetWeight(self):
        return Weight_Normal

    @service_invocation
    def Invoke(self, request: List_Identifiers_By_Type_Is_Request) -> tuple[List_Identifiers_By_Type_Is_Response | None, Exception | None]:
        graph = None
        opened_here = False
        response = None
        handler_error = None
        try:
            graph_identifier = request.GetGraphIdentifier()
            type_identifier = request.GetTypeIdentifier()
            limit = request.GetLimit()
            cursor, has_cursor = request.GetCursor()
            if (type(graph_identifier) is not bytes or len(graph_identifier) != _IDENTIFIER_LENGTH
                    or type(type_identifier) is not bytes or len(type_identifier) != _IDENTIFIER_LENGTH):
                raise Type_Identifier_Query_Invalid('Graph_Identifier and Type_Identifier must be valid identifiers')
            if type(limit) is not int or not 1 <= limit <= 256:
                raise Type_Identifier_Query_Limit_Invalid('page limit must be between 1 and 256')
            graph_cursor = _decode_cursor(cursor, type_identifier) if has_cursor else None
            graph = self.graph_opener(graph_identifier) if self.graph_opener is not None else self.graph
            opened_here = self.graph_opener is not None
            if graph is None:
                raise Type_Identifier_Query_Unavailable('no bound Graph capability can open this Graph')
            if graph.GetGraphIdentifier() != graph_identifier:
                raise Type_Identifier_Query_Stale('bound Graph capability names another Graph')
            try:
                page = graph.ListEdgesByEndpoint(type_identifier, _CLASSIFIES, False, limit, graph_cursor)
            except Graph_Error as refused:
                if refused.code == 'NodeNotFound' and not has_cursor:
                    response = List_Identifiers_By_Type_Is_Response((), None)
                elif refused.code == 'QueryStale':
                    raise Type_Identifier_Query_Stale(str(refused)) from refused
                elif refused.code == 'QueryLimitInvalid':
                    raise Type_Identifier_Query_Limit_Invalid(str(refused)) from refused
                else:
                    raise Type_Identifier_Query_Unavailable(str(refused)) from refused
            if response is None:
                identifiers = tuple(record.GetTargetIdentifier() for record in page.records)
                next_cursor = None if page.next_cursor is None else _encode_cursor(type_identifier, page.next_cursor)
                response = List_Identifiers_By_Type_Is_Response(identifiers, next_cursor)
        except Type_Identifier_Query_Error as refused:
            handler_error = List_Identifiers_By_Type_Is_Handler_Error(refused)
        except Exception as refused:
            reason = Type_Identifier_Query_Unavailable(str(refused))
            handler_error = List_Identifiers_By_Type_Is_Handler_Error(reason)
        finally:
            if opened_here and graph is not None:
                try:
                    close = getattr(graph, 'close', None)
                    if callable(close):
                        close()
                except Exception as refused:
                    if handler_error is None:
                        reason = Type_Identifier_Query_Unavailable(f'Graph capability could not be closed: {refused}')
                        handler_error = List_Identifiers_By_Type_Is_Handler_Error(reason)
                        response = None
        return response, handler_error

    def HandleIncoming(self, socket: Any, request: List_Identifiers_By_Type_Is_Request) -> tuple[List_Identifiers_By_Type_Is_Response | None, Exception | None]:
        del socket
        return self.Invoke(request)

