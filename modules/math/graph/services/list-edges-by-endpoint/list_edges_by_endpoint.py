#!/usr/bin/env python3
# For license and copyright information please see the LEGAL file in the code repository
from __future__ import annotations
from dataclasses import dataclass
from typing import Any
from importlib import import_module

_graph = import_module('modules.math.graph.graph')
Graph_Error = _graph.Graph_Error

@dataclass(frozen=True)
class List_Edges_By_Endpoint_Request:
    graph_identifier: bytes | None
    endpoint_identifier: bytes
    edge_type_identifier: bytes | None
    incoming: bool
    limit: int
    cursor: bytes | None = None

    def GetGraphIdentifierSelection(self) -> tuple[bytes | None, bool]:
        return self.graph_identifier, self.graph_identifier is not None

    def GetNodeIdentifier(self) -> bytes:
        return self.endpoint_identifier

    def GetEdgeType(self) -> tuple[bytes | None, bool]:
        return self.edge_type_identifier, self.edge_type_identifier is not None

    def GetIncoming(self) -> bool:
        return self.incoming

    def GetLimit(self) -> int:
        return self.limit

    def GetCursor(self) -> tuple[bytes | None, bool]:
        return self.cursor, self.cursor is not None

@dataclass(frozen=True)
class List_Edges_By_Endpoint_Response:
    records: tuple[Any, ...]
    revision: bytes
    next_cursor: bytes | None

    def GetRecords(self) -> tuple[Any, ...]:
        return self.records

    def GetRevision(self) -> bytes:
        return self.revision

    def GetNextCursor(self) -> tuple[bytes | None, bool]:
        return self.next_cursor, self.next_cursor is not None

class List_Edges_By_Endpoint_Handler_Error(Exception):

    def __init__(self, reason: Exception) -> None:
        super().__init__(str(reason))
        self.reason = reason

class List_Edges_By_Endpoint:

    def __init__(self, graph: Any) -> None:
        self.graph = graph

    def summary(self) -> str:
        return 'List Edges by Endpoint'

    def Do(self, request: List_Edges_By_Endpoint_Request) -> tuple[List_Edges_By_Endpoint_Response | None, Exception | None]:
        request_identifiers_valid = False
        try:
            graph_identifier, selected = request.GetGraphIdentifierSelection()
            if selected and (type(graph_identifier) is not bytes or len(graph_identifier) != 16):
                raise Graph_Error('InvalidIdentifier', 'Graph_Identifier must be 16 bytes')
            endpoint_identifier = request.GetNodeIdentifier()
            if type(endpoint_identifier) is not bytes or len(endpoint_identifier) != 16:
                raise Graph_Error('InvalidIdentifier', 'Graph_Node_Identifier must be 16 bytes')
            edge_type, given = request.GetEdgeType()
            if given and (type(edge_type) is not bytes or len(edge_type) != 16):
                raise Graph_Error('InvalidIdentifier', 'Type_Identifier must be 16 bytes')
            request_identifiers_valid = True
            if selected and graph_identifier != self.graph.GetGraphIdentifier():
                raise Graph_Error('QueryUnavailable', 'selected Graph is not invocation-bound')
            cursor, has_cursor = request.GetCursor()
            page = self.graph.ListEdgesByEndpoint(endpoint_identifier, edge_type if given else None,
                                                  request.GetIncoming(), request.GetLimit(),
                                                  cursor if has_cursor else None)
            return List_Edges_By_Endpoint_Response(page.records, page.revision, page.next_cursor), None
        except Graph_Error as refused:
            public_codes = {'NodeNotFound', 'QueryLimitInvalid', 'QueryStale', 'QueryUnavailable'}
            if refused.code in public_codes or (refused.code == 'InvalidIdentifier' and not request_identifiers_valid):
                reason = refused
            else:
                reason = Graph_Error('QueryUnavailable', refused.detail)
            return None, List_Edges_By_Endpoint_Handler_Error(reason)
        except Exception as refused:
            return None, List_Edges_By_Endpoint_Handler_Error(Graph_Error('QueryUnavailable', str(refused)))

    def Process(self, socket: Any, request: List_Edges_By_Endpoint_Request) -> tuple[List_Edges_By_Endpoint_Response | None, Exception | None]:
        del socket
        return self.Do(request)
