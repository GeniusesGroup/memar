#!/usr/bin/env python3
# For license and copyright information please see the LEGAL file in the code repository
"""Delete_Service removes one registered Service by Service_Identifier."""

from __future__ import annotations

from modules.process.scheduler.primitive.invocation import service_invocation
from modules.process.scheduler.primitive.weight import Weight_Normal

from dataclasses import dataclass
from importlib import import_module

SERVICE_IDENTIFIER = 'delete-service'


@dataclass(frozen=True)
class Delete_Service_Response:
    response_type: object
    codec: object
    fields: object

    def GetTypeIdentifier(self):
        getter = getattr(self.response_type, 'GetTypeIdentifier', None)
        return getter() if callable(getter) else getattr(self.response_type, 'type_id', self.response_type)

    def GetType(self):
        return self.response_type

    def GetCodec(self):
        return self.codec

    def GetFields(self):
        return self.fields


def delete_service(service_identifier: object, registry=None) -> None:
    store = registry
    if store is None:
        store = import_module('modules.process.service.services.register-service.composition').process_services()
    held = store.get_by_id(service_identifier)
    if held is None:
        raise LookupError(f'Service {service_identifier!r} not found')
    store.delete(held)


class Delete_Service:

    def __init__(self, registry=None, response_type=None, response_codec=None, response_fields=None) -> None:
        self.registry = registry
        self.response_type = response_type
        self.response_codec = response_codec
        self.response_fields = response_fields

    def GetServiceIdentifier(self):
        return SERVICE_IDENTIFIER

    def summary(self) -> str:
        return 'Delete Service'

    def GetTypeIdentifier(self):
        return SERVICE_IDENTIFIER

    def GetActionType(self) -> str:
        return 'write'

    def GetWeight(self):
        return Weight_Normal

    @service_invocation
    def Invoke(self, request: object):
        if self.response_type is None or self.response_codec is None or not callable(self.response_fields):
            return None, ValueError('Delete_Service requires its Response Type, Codec, and Fields composition')
        getter = getattr(request, 'GetServiceIdentifier', None)
        if not callable(getter):
            return None, TypeError('Delete_Service Request does not provide GetServiceIdentifier')
        identifier = getter()
        if isinstance(identifier, tuple) and len(identifier) == 2:
            identifier, error = identifier
            if error is not None:
                return None, error
        if identifier is None or identifier == '':
            return None, ValueError('Delete_Service requires a Service_Identifier')
        try:
            fields = self.response_fields()
            delete_service(identifier, registry=self.registry)
            return Delete_Service_Response(self.response_type, self.response_codec, fields), None
        except (LookupError, TypeError, ValueError) as failure:
            return None, failure

    def HandleIncoming(self, socket: object, request: object):
        del socket
        return self.Invoke(request)
