#!/usr/bin/env python3
# For license and copyright information please see the LEGAL file in the code repository
"""Get_Service — one Service by Service_Identifier (detail; not a list)."""
from __future__ import annotations
from importlib import import_module

SERVICE_IDENTIFIER = 'get-service'


def get_service(operation_id: str, registry=None) -> object:
    store = registry
    if store is None:
        store = import_module('modules.process.service.services.register-service.composition').process_services()
    held = store.get_by_id(operation_id)
    if held is None:
        raise LookupError(f'service {operation_id!r} not found')
    return held


class Get_Service:

    def operation_id(self) -> str:
        return SERVICE_IDENTIFIER

    def summary(self) -> str:
        return 'Get Service'

    def do(self, *, service_identifier: str = '', registry=None):
        if not service_identifier:
            raise ValueError('Get_Service requires a Service_Identifier')
        return get_service(service_identifier, registry=registry)
