#!/usr/bin/env python3
# For license and copyright information please see the LEGAL file in the code repository
"""Get_Service retrieves one Service and its matching registration."""

from __future__ import annotations

from modules.process.scheduler.primitive.invocation import service_invocation
from modules.process.scheduler.primitive.weight import Weight_Normal

from dataclasses import dataclass
from importlib import import_module

SERVICE_IDENTIFIER = 'get-service'


@dataclass(frozen=True)
class Get_Service_Response:
    response_type: object
    codec: object
    fields: object
    service: object
    registration: object

    def GetTypeIdentifier(self):
        getter = getattr(self.response_type, 'GetTypeIdentifier', None)
        return getter() if callable(getter) else getattr(self.response_type, 'type_id', self.response_type)

    def GetType(self):
        return self.response_type

    def GetCodec(self):
        return self.codec

    def GetFields(self):
        return self.fields

    def GetService(self):
        return self.service

    def GetServiceRegistration(self):
        return self.registration


def get_service(service_identifier: object, registry=None) -> tuple[object, object]:
    store = registry
    if store is None:
        store = import_module('modules.process.service.services.register-service.composition').process_services()
    selected = store.get_registered_by_id(service_identifier)
    if selected is None:
        raise LookupError(f'typed Service registration {service_identifier!r} not found')
    return selected


class Get_Service:

    def __init__(self, registry=None, response_type=None, response_codec=None, response_fields=None) -> None:
        self.registry = registry
        self.response_type = response_type
        self.response_codec = response_codec
        self.response_fields = response_fields

    def GetServiceIdentifier(self):
        return SERVICE_IDENTIFIER

    def summary(self) -> str:
        return 'Get Service'

    def GetTypeIdentifier(self):
        return SERVICE_IDENTIFIER

    def GetActionType(self) -> str:
        return 'read'

    def GetWeight(self):
        return Weight_Normal

    @service_invocation
    def Invoke(self, request: object):
        if self.response_type is None or self.response_codec is None or not callable(self.response_fields):
            return None, ValueError('Get_Service requires its Response Type, Codec, and Fields composition')
        service_identifier, error = _request_value(request, 'GetServiceIdentifier')
        if error is not None:
            return None, error
        if service_identifier is None or service_identifier == '':
            return None, ValueError('Get_Service requires a Service_Identifier')
        try:
            service, registration = get_service(service_identifier, registry=self.registry)
            fields = self.response_fields(service, registration)
            return Get_Service_Response(self.response_type, self.response_codec, fields, service, registration), None
        except (LookupError, TypeError, ValueError) as failure:
            return None, failure

    def HandleIncoming(self, socket: object, request: object):
        del socket
        return self.Invoke(request)


def _request_value(request: object, getter_name: str):
    getter = getattr(request, getter_name, None)
    if not callable(getter):
        return None, TypeError(f'Get_Service Request does not provide {getter_name}')
    answer = getter()
    if isinstance(answer, tuple) and len(answer) == 2:
        value, error = answer
        return value, error
    return answer, None
