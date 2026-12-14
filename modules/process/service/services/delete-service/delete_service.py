#!/usr/bin/env python3
# For license and copyright information please see the LEGAL file in the code repository
"""Delete_Service — remove one enrolled Service by Service_Identifier."""
from __future__ import annotations
from importlib import import_module

SERVICE_IDENTIFIER = 'delete-service'


def delete_service(operation_id: str, registry=None) -> None:
    store = registry
    if store is None:
        store = import_module('modules.process.service.services.register-service.composition').process_services()
    held = store.get_by_id(operation_id)
    if held is None:
        raise LookupError(f'service {operation_id!r} not found')
    store.delete(held)


class Delete_Service:

    def operation_id(self) -> str:
        return SERVICE_IDENTIFIER

    def summary(self) -> str:
        return 'Delete Service'

    def do(self, *, service_identifier: str = '', registry=None):
        if not service_identifier:
            raise ValueError('Delete_Service requires a Service_Identifier')
        delete_service(service_identifier, registry=registry)
        return None
