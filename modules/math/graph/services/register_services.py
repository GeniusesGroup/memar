#!/usr/bin/env python3
# For license and copyright information please see the LEGAL file in the code repository
from __future__ import annotations

from modules.process.scheduler.primitive.invocation import service_invocation
from modules.process.scheduler.primitive.weight import Weight_Normal
from importlib import import_module
from typing import Any

_graph_service_module = import_module(
    'modules.math.graph.services.list-edges-by-endpoint.list_edges_by_endpoint')
List_Edges_By_Endpoint = _graph_service_module.List_Edges_By_Endpoint
List_Edges_By_Endpoint_Request = _graph_service_module.List_Edges_By_Endpoint_Request
List_Edges_By_Endpoint_Response = _graph_service_module.List_Edges_By_Endpoint_Response

_listing = import_module('modules.math.graph.services.list-graphs.list_graphs')
List_Graphs = _listing.List_Graphs
List_Graphs_Request = _listing.List_Graphs_Request
List_Graphs_Response = _listing.List_Graphs_Response


class _Typed_Graph_Response:
    __slots__ = ('__value', '__type_identifier')

    def __init__(self, value: object, type_identifier: object) -> None:
        self.__value = value
        self.__type_identifier = type_identifier

    def GetTypeIdentifier(self):
        return self.__type_identifier

    def __getattr__(self, name: str):
        return getattr(self.__value, name)


class _Registered_Graph_Service:
    """Bind the explicit Khayyam registration metadata to the Graph handler."""

    __slots__ = ('__handler', '__registration', '__request_type', '__response_type')

    def __init__(self, handler: object, registration: object, request_type: type, response_type: type) -> None:
        self.__handler = handler
        self.__registration = registration
        self.__request_type = request_type
        self.__response_type = response_type

    def GetServiceIdentifier(self):
        return self.__registration.GetServiceIdentifier()

    def GetTypeIdentifier(self):
        return self.GetServiceIdentifier()

    def GetActionType(self):
        return _metadata_value(self.__registration, 'GetActionType', 'action_type')

    def GetWeight(self):
        return Weight_Normal

    @service_invocation
    def Invoke(self, request: object):
        value = getattr(request, 'value', request)
        if not isinstance(value, self.__request_type):
            return None, TypeError(f'Graph Request does not realize {self.__request_type.__name__}')
        response, error = self.__handler.Invoke(value)
        if error is not None:
            return None, error
        if not isinstance(response, self.__response_type):
            return None, TypeError(f'Graph handler returned an invalid {self.__response_type.__name__}')
        response_type = _metadata_value(self.__registration, 'GetResponseType', 'response_type')
        return _Typed_Graph_Response(response, _type_identifier(response_type)), None

    def HandleIncoming(self, socket: object, request: object):
        del socket
        return self.Invoke(request)


def register_graph_services(service_registrar: Any, graph_runtime: Any, registration: Any) -> _Registered_Graph_Service:
    """Register Graph handlers with explicit Process metadata through its trusted composition capability."""
    if service_registrar is None or not callable(getattr(service_registrar, 'register', None)):
        raise TypeError('a Process registration capability is required')
    if graph_runtime is None:
        raise ValueError('an invocation-scoped Graph runtime is required')
    if registration is None:
        raise ValueError('an explicit Process Service_Registration is required')
    handler = List_Edges_By_Endpoint(graph_runtime=graph_runtime)
    service = _Registered_Graph_Service(handler, registration, List_Edges_By_Endpoint_Request, List_Edges_By_Endpoint_Response)
    refusal = service_registrar.register(registration, service)
    if refusal is not None:
        if isinstance(refusal, BaseException):
            raise refusal
        raise RuntimeError(f'Graph Service registration was refused: {refusal}')
    return service


def register_graph_listing(service_registrar: Any, identities: Any, scope: bytes, registration: Any) -> _Registered_Graph_Service:
    """Register listing for an explicitly authorized Graph identity set."""
    if service_registrar is None or not callable(getattr(service_registrar, 'register', None)):
        raise TypeError('a Process registration capability is required')
    if identities is None or type(scope) is not bytes or not scope:
        raise ValueError('an authorized Graph identity set and scope are required')
    if registration is None:
        raise ValueError('an explicit Process Service_Registration is required')
    service = _Registered_Graph_Service(List_Graphs(identities, scope), registration, List_Graphs_Request, List_Graphs_Response)
    refusal = service_registrar.register(registration, service)
    if refusal is not None:
        if isinstance(refusal, BaseException):
            raise refusal
        raise RuntimeError(f'Graph Service registration was refused: {refusal}')
    return service


def _metadata_value(metadata: object, getter_name: str, attribute_name: str):
    getter = getattr(metadata, getter_name, None)
    if callable(getter):
        return getter()
    value = getattr(metadata, attribute_name, None)
    return value() if callable(value) else value


def _type_identifier(type_value: object):
    getter = getattr(type_value, 'GetTypeIdentifier', None) or getattr(type_value, 'get_type_identifier', None)
    if callable(getter):
        return getter()
    return getattr(type_value, 'type_id', type_value)
