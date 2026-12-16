#!/usr/bin/env python3
# For license and copyright information please see the LEGAL file in the code repository
from __future__ import annotations

from modules.process.scheduler.primitive.invocation import service_invocation
from modules.process.scheduler.primitive.weight import Weight_Normal

from dataclasses import dataclass
from importlib import import_module
from typing import Any
import uuid

from modules.math.type.labels.type_is import Label_Type_Is


_edges = import_module('modules.math.graph.services.list-edges-by-endpoint.list_edges_by_endpoint')
_TYPE_IS = uuid.UUID(Label_Type_Is.id).bytes


@dataclass(frozen=True)
class Has_Type_Is_Request:
    identifier: bytes
    type_identifier: bytes

    def GetIdentifier(self) -> bytes:
        return self.identifier

    def GetTypeIdentifier(self) -> bytes:
        return self.type_identifier


@dataclass(frozen=True)
class Has_Type_Is_Response:
    present: bool

    def GetPresent(self) -> bool:
        return self.present


class Has_Type_Is_Handler_Error(Exception):
    code = 'TypeQueryUnavailable'

    def __init__(self, reason: Exception) -> None:
        super().__init__(str(reason))
        self.reason = reason
        self.code = getattr(reason, 'code', self.code)


class Has_Type_Is:
    """Type-owned membership check, scoped to the Graph capability it is bound to."""

    def __init__(self, graph: Any) -> None:
        self.graph = graph

    def GetWeight(self):
        return Weight_Normal

    @service_invocation
    def Invoke(self, request: Has_Type_Is_Request) -> tuple[Has_Type_Is_Response | None, Exception | None]:
        try:
            identifier = request.GetIdentifier()
            type_identifier = request.GetTypeIdentifier()
            if type(identifier) is not bytes or len(identifier) != 16 or type(type_identifier) is not bytes or len(type_identifier) != 16:
                raise ValueError('Identifier and Type_Identifier must be 16-byte values')

            cursor = None
            while True:
                graph_identifier = self.graph.GetGraphIdentifier()
                edge_request = _edges.List_Edges_By_Endpoint_Request(
                    graph_identifier=graph_identifier,
                    endpoint_identifier=identifier,
                    edge_type_identifier=_TYPE_IS,
                    incoming=False,
                    limit=256,
                    cursor=cursor,
                )
                page, error = _edges.List_Edges_By_Endpoint(self.graph).Invoke(edge_request)
                if error is not None or page is None:
                    reason = getattr(error, 'reason', error) or RuntimeError('Graph returned no Type_Is page')
                    if getattr(reason, 'code', None) == 'NodeNotFound' and cursor is None:
                        return Has_Type_Is_Response(False), None
                    raise reason
                if any(edge.GetTargetIdentifier() == type_identifier for edge in page.GetRecords()):
                    return Has_Type_Is_Response(True), None
                cursor, has_cursor = page.GetNextCursor()
                if not has_cursor:
                    return Has_Type_Is_Response(False), None
        except Exception as refused:
            return None, Has_Type_Is_Handler_Error(refused)

    def HandleIncoming(self, socket: Any, request: Has_Type_Is_Request) -> tuple[Has_Type_Is_Response | None, Exception | None]:
        del socket
        return self.Invoke(request)
