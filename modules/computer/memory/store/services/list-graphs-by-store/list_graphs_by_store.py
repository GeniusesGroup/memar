#!/usr/bin/env python3
# For license and copyright information please see the LEGAL file in the code repository
from __future__ import annotations
from dataclasses import dataclass
from importlib import import_module
from typing import Any

_catalog = import_module('modules.computer.memory.store.catalog')
CatalogLimitInvalid = _catalog.CatalogLimitInvalid
CatalogStale = _catalog.CatalogStale

@dataclass(frozen=True)
class List_Graphs_By_Store_Request:
    store_identifier: bytes
    limit: int
    cursor: bytes | None = None

    def GetStoreIdentifier(self) -> bytes:
        return self.store_identifier

    def GetLimit(self) -> int:
        return self.limit

    def GetCursor(self) -> tuple[bytes | None, bool]:
        return self.cursor, self.cursor is not None

@dataclass(frozen=True)
class List_Graphs_By_Store_Response:
    graph_identifiers: tuple[bytes, ...]
    revision: bytes
    next_cursor: bytes | None

    def GetGraphIdentifiers(self) -> tuple[bytes, ...]:
        return self.graph_identifiers

    def GetRevision(self) -> bytes:
        return self.revision

    def GetNextCursor(self) -> tuple[bytes | None, bool]:
        return self.next_cursor, self.next_cursor is not None

class List_Graphs_By_Store_Handler_Error(Exception):
    """A Store Graph catalog refusal returned on the handler error channel."""

    def __init__(self, reason: Exception) -> None:
        super().__init__(str(reason))
        self.reason = reason

class List_Graphs_By_Store:

    def __init__(self, store_catalog: Any) -> None:
        self.store_catalog = store_catalog

    def summary(self) -> str:
        return 'List Graphs by Store'

    def Do(self, request: List_Graphs_By_Store_Request) -> tuple[List_Graphs_By_Store_Response | None, Exception | None]:
        try:
            cursor, given = request.GetCursor()
            page = self.store_catalog.list_graphs_by_store(
                request.GetStoreIdentifier(), request.GetLimit(), cursor if given else None
            )
            return List_Graphs_By_Store_Response(page.graph_identifiers, page.revision, page.next_cursor), None
        except _catalog.CatalogError as refused:
            return None, List_Graphs_By_Store_Handler_Error(refused)
        except Exception as refused:
            return None, List_Graphs_By_Store_Handler_Error(refused)

    def Process(self, socket: Any, request: List_Graphs_By_Store_Request) -> tuple[List_Graphs_By_Store_Response | None, Exception | None]:
        del socket
        return self.Do(request)
