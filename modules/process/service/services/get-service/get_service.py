#!/usr/bin/env python3
# For license and copyright information please see the LEGAL file in the code repository
"""Get_Service — one typed Service registration by Service_Identifier."""
from __future__ import annotations

from dataclasses import dataclass
from importlib import import_module


SERVICE_IDENTIFIER = 'get-service'


@dataclass(frozen=True)
class Get_Service_Response:
    """One Process registration detail: its executable Service and immutable metadata."""

    service: object
    service_registration: object

    def GetService(self):
        return self.service

    def GetServiceRegistration(self):
        return self.service_registration


def get_service(service_identifier: object, registry=None) -> Get_Service_Response:
    store = registry
    if store is None:
        store = import_module('modules.process.service.services.register-service.composition').process_services()
    selected = store.get_registered_by_id(service_identifier)
    if selected is None:
        raise LookupError(f'typed Service registration {service_identifier!r} not found')
    service, registration = selected
    return Get_Service_Response(service, registration)


class Get_Service:

    def __init__(self, registry=None) -> None:
        self.registry = registry

    def operation_id(self) -> str:
        return SERVICE_IDENTIFIER

    def summary(self) -> str:
        return 'Get Service'

    def Do(self, request: object):
        service_identifier, error = _request_value(request, 'GetServiceIdentifier')
        if error is not None:
            return None, error
        if service_identifier is None or service_identifier == '':
            return None, ValueError('Get_Service requires a Service_Identifier')
        try:
            return get_service(service_identifier, registry=self.registry), None
        except (LookupError, TypeError, ValueError) as failure:
            return None, failure


def _request_value(request: object, getter_name: str):
    getter = getattr(request, getter_name, None)
    if not callable(getter):
        return None, TypeError(f'Get_Service Request does not provide {getter_name}')
    answer = getter()
    if isinstance(answer, tuple) and len(answer) == 2:
        value, error = answer
        return value, error
    return answer, None
