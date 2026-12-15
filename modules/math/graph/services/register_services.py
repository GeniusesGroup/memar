#!/usr/bin/env python3
# For license and copyright information please see the LEGAL file in the code repository
from __future__ import annotations
from importlib import import_module
from typing import Any

_graph_service_module = import_module(
    'modules.math.graph.services.list-edges-by-endpoint.list_edges_by_endpoint')
List_Edges_By_Endpoint = _graph_service_module.List_Edges_By_Endpoint
List_Edges_By_Endpoint_Request = _graph_service_module.List_Edges_By_Endpoint_Request
List_Edges_By_Endpoint_Response = _graph_service_module.List_Edges_By_Endpoint_Response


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

    __slots__ = ('__handler', '__registration')

    def __init__(self, handler: object, registration: object) -> None:
        self.__handler = handler
        self.__registration = registration

    def GetServiceIdentifier(self):
        return self.__registration.GetServiceIdentifier()

    def GetOperationIdentifier(self):
        return self.GetServiceIdentifier()

    def GetTypeIdentifier(self):
        return self.GetServiceIdentifier()

    def GetActionType(self):
        return _metadata_value(self.__registration, 'GetActionType', 'action_type')

    def Do(self, request: object):
        value = getattr(request, 'value', request)
        if not isinstance(value, List_Edges_By_Endpoint_Request):
            return None, TypeError('Graph Request does not realize List_Edges_By_Endpoint_Request')
        response, error = self.__handler.Do(value)
        if error is not None:
            return None, error
        if not isinstance(response, List_Edges_By_Endpoint_Response):
            return None, TypeError('Graph handler returned an invalid List_Edges_By_Endpoint_Response')
        response_type = _metadata_value(self.__registration, 'GetResponseType', 'response_type')
        return _Typed_Graph_Response(response, _type_identifier(response_type)), None

    def Process(self, socket: object, request: object):
        del socket
        return self.Do(request)


def register_graph_services(service_registrar: Any, graph_runtime: Any, registration: Any) -> _Registered_Graph_Service:
    """Register Graph handlers with explicit Process metadata through its trusted composition capability."""
    if service_registrar is None or not callable(getattr(service_registrar, 'register', None)):
        raise TypeError('a Process registration capability is required')
    if graph_runtime is None:
        raise ValueError('an invocation-scoped Graph runtime is required')
    if registration is None:
        raise ValueError('an explicit Process Service_Registration is required')
    handler = List_Edges_By_Endpoint(graph_runtime=graph_runtime)
    service = _Registered_Graph_Service(handler, registration)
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
