#!/usr/bin/env python3
# For license and copyright information please see the LEGAL file in the code repository
from __future__ import annotations

from importlib import import_module


def register_services(services, graph_opener=None) -> None:
    module = import_module("modules.math.type.services.put-type-is.put_type_is")
    runtime = _Graph_Opener_Runtime(graph_opener) if graph_opener is not None else None
    # A Process-wide catalog cannot bind the same Graph runtime to concurrent
    # invocations. Graph-backed Type services are registered by invocation
    # composition, where their Graph runtime has one owner.
    if runtime is None:
        return
    registration_type = import_module(
        'modules.process.service.services.register-service.registration'
    ).Service_Registration
    process_error = import_module('modules.process.error.error').Error
    registration = registration_type(
        module.SERVICE_IDENTIFIER, module.ACTION_TYPE, module.REQUEST_TYPE_IDENTIFIER,
        module.RESPONSE_TYPE_IDENTIFIER, process_error,
    )
    register_type_service(services, runtime, registration)
    listing = import_module("modules.math.type.services.list-identifiers-by-type-is.list_identifiers_by_type_is")
    register = getattr(services, 'register', None)
    if callable(getattr(services, 'services', None)) and callable(register):
        register(listing.List_Identifiers_By_Type_Is(graph_opener=graph_opener))


def register_type_service(service_registrar, graph_runtime, registration):
    """Register the Type mutation through the caller's Process capability and Graph scope."""
    if service_registrar is None or not callable(getattr(service_registrar, 'register', None)):
        raise TypeError('a Process registration capability is required')
    if graph_runtime is None:
        raise ValueError('an invocation-scoped Graph runtime is required')
    module = import_module("modules.math.type.services.put-type-is.put_type_is")
    if registration is None:
        raise ValueError('explicit Process Service_Registration metadata is required')
    handler = module.Put_Type_Is(graph_runtime=graph_runtime)
    refusal = service_registrar.register(registration, handler)
    if refusal is not None:
        if isinstance(refusal, BaseException):
            raise refusal
        raise RuntimeError(f'Type Put_Type_Is registration was refused: {refusal}')
    return handler


def type_service_registration():
    module = import_module("modules.math.type.services.put-type-is.put_type_is")
    process_error = import_module('modules.process.error.error').Error
    registration_type = import_module(
        'modules.process.service.services.register-service.registration'
    ).Service_Registration
    return registration_type(
        module.SERVICE_IDENTIFIER, module.ACTION_TYPE, module.REQUEST_TYPE_IDENTIFIER,
        module.RESPONSE_TYPE_IDENTIFIER, process_error,
    )


class _Graph_Opener_Runtime:
    """Stateless adapter that scopes one Graph object to one Type handler call."""

    def __init__(self, opener) -> None:
        self.opener = opener

    def AcquireGraph(self, selection):
        identifier, given = selection.Get__Graph_Identifier_Selection()
        return self.opener(identifier if given else None)

    def ReleaseGraph(self, graph):
        close = getattr(graph, 'close', None)
        if callable(close):
            close()
        return None
