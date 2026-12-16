#!/usr/bin/env python3
# For license and copyright information please see the LEGAL file in the code repository
from __future__ import annotations

from modules.process.scheduler.primitive.invocation import service_invocation
from modules.process.scheduler.primitive.weight import Weight_Normal
import uuid
from importlib import import_module
from dataclasses import dataclass
from typing import Any
from modules.math.type.labels.classifies import Label_Classifies
from modules.math.type.labels.type_is import Label_Type_Is
Process_Error = import_module('modules.process.error.error').Error

_m_graph = import_module('modules-plugable.math.graph.graph')
Graph_PutEdge = _m_graph.Graph_PutEdge
TYPE_IS = uuid.UUID(Label_Type_Is.id).bytes
CLASSIFIES = uuid.UUID(Label_Classifies.id).bytes
SERVICE_IDENTIFIER = uuid.UUID('b149905b-3ede-500c-a29c-cb6b8faad277').bytes
REQUEST_TYPE_IDENTIFIER = uuid.UUID('9775356c-880e-5473-a3c9-b08a956a6630').bytes
RESPONSE_TYPE_IDENTIFIER = uuid.UUID('415eaba7-c48a-539d-b5f7-bebaa397f406').bytes
ACTION_TYPE = 'update'


@dataclass(frozen=True)
class Graph_Identifier_Selection:
    identifier: bytes | None

    def Get__Graph_Identifier_Selection(self):
        return self.identifier, self.identifier is not None


@dataclass(frozen=True)
class Put_Type_Is_Request:
    graph_identifier: bytes | None
    node_identifier: bytes
    type_identifier: bytes

    def GetTypeIdentifier(self) -> bytes:
        return REQUEST_TYPE_IDENTIFIER

    def GetGraphIdentifierSelection(self):
        return Graph_Identifier_Selection(self.graph_identifier).Get__Graph_Identifier_Selection()

    def GetNode(self):
        return self.node_identifier

    def GetType(self):
        return self.type_identifier


@dataclass(frozen=True)
class Put_Type_Is_Response:

    def GetTypeIdentifier(self) -> bytes:
        return RESPONSE_TYPE_IDENTIFIER


class Put_Type_Is_Handler_Error(Process_Error):
    def __init__(self, code: str, detail: str) -> None:
        super().__init__(detail)
        self.code = code
        self.detail = detail


def put_type_is(graph, node: bytes, type_id: bytes) -> Any:
    """Puts (node)-[:type_is]->(type) and (type)-[:classifies]->(node)."""
    return graph.put_edge(Graph_PutEdge(graph.layout, node, TYPE_IS, type_id, CLASSIFIES))


class Put_Type_Is:
    """Type-owned Process Service; Graph access is bound to the individual invocation."""

    def __init__(self, graph_runtime: Any=None) -> None:
        self.graph_runtime = graph_runtime

    def GetServiceIdentifier(self):
        return SERVICE_IDENTIFIER

    def summary(self) -> str:
        return 'Put Type_Is'

    def GetTypeIdentifier(self) -> bytes:
        return SERVICE_IDENTIFIER

    def GetActionType(self) -> str:
        return ACTION_TYPE

    def GetWeight(self):
        return Weight_Normal

    @service_invocation
    def Invoke(self, request: Put_Type_Is_Request):
        graph = None
        acquired = False
        response = None
        failure = None
        try:
            graph_identifier, selected = request.GetGraphIdentifierSelection()
            node = request.GetNode()
            type_identifier = request.GetType()
            if selected and (type(graph_identifier) is not bytes or len(graph_identifier) != 16):
                raise Put_Type_Is_Handler_Error('InvalidIdentifier', 'Graph_Identifier must be 16 bytes')
            if type(node) is not bytes or len(node) != 16:
                raise Put_Type_Is_Handler_Error('InvalidIdentifier', 'Identifier must be 16 bytes')
            if type(type_identifier) is not bytes or len(type_identifier) != 16:
                raise Put_Type_Is_Handler_Error('InvalidIdentifier', 'Type_Identifier must be 16 bytes')
            if self.graph_runtime is None:
                raise Put_Type_Is_Handler_Error('QueryUnavailable', 'no invocation-bound Graph runtime is available')
            graph = self.graph_runtime.AcquireGraph(Graph_Identifier_Selection(graph_identifier))
            acquired = graph is not None
            if graph is None:
                raise Put_Type_Is_Handler_Error('QueryUnavailable', 'Graph runtime did not bind a Graph to this invocation')
            if selected and graph.GetGraphIdentifier() != graph_identifier:
                raise Put_Type_Is_Handler_Error('QueryUnavailable', 'selected Graph differs from the invocation binding')
            result = put_type_is(graph, node, type_identifier)
            if isinstance(result, BaseException):
                raise result
            response = Put_Type_Is_Response()
        except Put_Type_Is_Handler_Error as refused:
            failure = refused
        except Exception as refused:
            failure = Put_Type_Is_Handler_Error('QueryUnavailable', str(refused))
        finally:
            if acquired:
                try:
                    release_error = self.graph_runtime.ReleaseGraph(graph)
                    if release_error is not None:
                        raise release_error
                except Exception as refused:
                    failure = Put_Type_Is_Handler_Error('QueryUnavailable', f'Graph could not be released: {refused}')
                    response = None
        return response, failure

    def HandleIncoming(self, socket: object, request: Put_Type_Is_Request):
        del socket
        return self.Invoke(request)


def invoke_put_type_is(node_identifier: bytes, type_identifier: bytes, graph_runtime: Any):
    """Retrieve this Type Service inside one consumer-owned Process scope and call it."""
    process = import_module('modules.process.service.services.register-service.composition')
    composition = import_module('modules.math.type.services.register_services')
    scope = process.new_service_scope()
    composition.register_type_service(scope.registrar, graph_runtime, composition.type_service_registration())
    service = scope.registry.get_by_id(SERVICE_IDENTIFIER)
    if service is None:
        return None, LookupError(f'Type Service {SERVICE_IDENTIFIER!r} is not registered')
    return service.Invoke(Put_Type_Is_Request(None, node_identifier, type_identifier))
