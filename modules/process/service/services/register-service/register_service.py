#!/usr/bin/env python3
# For license and copyright information please see the LEGAL file in the code repository
"""Register_Service — enroll one Service into the process registry store."""
from __future__ import annotations

from modules.process.scheduler.primitive.invocation import service_invocation
from modules.process.scheduler.primitive.weight import Weight_Normal
from importlib import import_module
from dataclasses import dataclass

SERVICE_IDENTIFIER = 'register-service'


@dataclass(frozen=True)
class Register_Service_Response:
    response_type: object
    codec: object
    fields: object
    service_identifier: object

    def GetTypeIdentifier(self):
        getter = getattr(self.response_type, 'GetTypeIdentifier', None)
        return getter() if callable(getter) else getattr(self.response_type, 'type_id', self.response_type)

    def GetServiceIdentifier(self):
        return self.service_identifier

    def GetType(self):
        return self.response_type

    def GetCodec(self):
        return self.codec

    def GetFields(self):
        return self.fields


def register_service(service: object, registration: object, registry=None):
    store = registry
    if store is None:
        store = import_module('modules.process.service.services.register-service.composition').process_services()
    try:
        store.register_typed(registration, service)
    except (TypeError, ValueError) as error:
        return error
    return None


class Register_Service:

    def __init__(self, registry=None, response_type=None, response_codec=None, response_fields=None) -> None:
        self.registry = registry
        self.response_type = response_type
        self.response_codec = response_codec
        self.response_fields = response_fields

    def GetServiceIdentifier(self):
        return SERVICE_IDENTIFIER

    def summary(self) -> str:
        return 'Register Service'

    def GetTypeIdentifier(self):
        return SERVICE_IDENTIFIER

    def GetActionType(self) -> str:
        return 'write'

    def GetWeight(self):
        return Weight_Normal

    @service_invocation
    def Invoke(self, request: object):
        service, service_error = _request_value(request, 'GetService')
        registration, registration_error = _request_value(request, 'GetServiceRegistration')
        if service_error is not None:
            return None, service_error
        if registration_error is not None:
            return None, registration_error
        if service is None or registration is None:
            return None, ValueError(
                'Register_Service requires an executable Service and explicit Service_Registration metadata')
        if self.response_type is None or self.response_codec is None or not callable(self.response_fields):
            return None, ValueError(
                'Register_Service requires its Response Type, Codec, and Fields composition')
        refusal = register_service(service, registration, registry=self.registry)
        if refusal is not None:
            return None, refusal
        service_identifier = _request_value(registration, 'GetServiceIdentifier')[0]
        fields = self.response_fields(service_identifier)
        return Register_Service_Response(self.response_type, self.response_codec, fields, service_identifier), None

    def HandleIncoming(self, socket: object, request: object):
        del socket
        return self.Invoke(request)


def _request_value(request: object, getter_name: str):
    getter = getattr(request, getter_name, None)
    if not callable(getter):
        return None, TypeError(f'Register_Service Request does not provide {getter_name}')
    answer = getter()
    if isinstance(answer, tuple) and len(answer) == 2:
        value, error = answer
        return value, error
    return answer, None
