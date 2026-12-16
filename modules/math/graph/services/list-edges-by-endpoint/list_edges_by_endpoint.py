#!/usr/bin/env python3
# For license and copyright information please see the LEGAL file in the code repository
from __future__ import annotations

from modules.process.scheduler.primitive.invocation import service_invocation
from modules.process.scheduler.primitive.weight import Weight_Normal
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

@dataclass(frozen=True)
class _Graph_Identifier_Selection:

    identifier: bytes | None
    given: bool

    def Get__Graph_Identifier_Selection(self) -> tuple[bytes | None, bool]:
        return self.identifier, self.given


class List_Edges_By_Endpoint:

    SERVICE_IDENTIFIER = '20261117-T120728Z-30848'

    def __init__(self, graph: Any=None, graph_runtime: Any=None) -> None:
        if graph is not None and graph_runtime is not None:
            raise ValueError('provide either a legacy Graph or an invocation Graph runtime')
        self.graph = graph
        self.graph_runtime = graph_runtime

    def GetServiceIdentifier(self):
        return self.SERVICE_IDENTIFIER

    def GetTypeIdentifier(self):
        return self.GetServiceIdentifier()

    def summary(self) -> str:
        return 'List Edges by Endpoint'

    def GetWeight(self):
        return Weight_Normal

    @service_invocation
    def Invoke(self, request: List_Edges_By_Endpoint_Request) -> tuple[List_Edges_By_Endpoint_Response | None, Exception | None]:
        request_identifiers_valid = False
        graph = self.graph
        acquired = False
        response = None
        handler_error = None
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
            if self.graph_runtime is not None:
                selection = _Graph_Identifier_Selection(graph_identifier, selected)
                graph = self.graph_runtime.AcquireGraph(selection)
                acquired = graph is not None
            if graph is None:
                raise Graph_Error('QueryUnavailable', 'no Graph is bound to this invocation')
            if selected and graph_identifier != graph.GetGraphIdentifier():
                raise Graph_Error('QueryUnavailable', 'selected Graph does not match the invocation binding')
            cursor, has_cursor = request.GetCursor()
            page = graph.ListEdgesByEndpoint(endpoint_identifier, edge_type if given else None,
                                              request.GetIncoming(), request.GetLimit(),
                                              cursor if has_cursor else None)
            response = List_Edges_By_Endpoint_Response(page.records, page.revision, page.next_cursor)
        except Graph_Error as refused:
            public_codes = {'NodeNotFound', 'QueryLimitInvalid', 'QueryStale', 'QueryUnavailable'}
            if refused.code in public_codes or (refused.code == 'InvalidIdentifier' and not request_identifiers_valid):
                reason = refused
            else:
                reason = Graph_Error('QueryUnavailable', refused.detail)
            handler_error = List_Edges_By_Endpoint_Handler_Error(reason)
        except Exception as refused:
            handler_error = List_Edges_By_Endpoint_Handler_Error(Graph_Error('QueryUnavailable', str(refused)))
        finally:
            if acquired:
                try:
                    release_error = self.graph_runtime.ReleaseGraph(graph)
                    if isinstance(release_error, Graph_Error):
                        raise release_error
                except Exception as refused:
                    reason = Graph_Error('QueryUnavailable', f'Graph could not be released: {refused}')
                    handler_error = List_Edges_By_Endpoint_Handler_Error(reason)
                    response = None
        return response, handler_error

    def HandleIncoming(self, socket: Any, request: List_Edges_By_Endpoint_Request) -> tuple[List_Edges_By_Endpoint_Response | None, Exception | None]:
        del socket
        return self.Invoke(request)
