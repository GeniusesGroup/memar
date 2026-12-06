#!/usr/bin/env python3
# For license and copyright information please see the LEGAL file in the code repository
"""Register_Service — enroll one Service into the process registry store."""
from __future__ import annotations
from importlib import import_module

SERVICE_IDENTIFIER = 'register-service'


def register_service(service: object, registry=None) -> None:
    store = registry
    if store is None:
        store = import_module('modules.process.service.composition').process_services()
    store.register(service)


class Register_Service:

    def operation_id(self) -> str:
        return SERVICE_IDENTIFIER

    def summary(self) -> str:
        return 'Register Service'

    def do(self, *, service=None, registry=None):
        if service is None:
            raise ValueError('Register_Service requires a service')
        register_service(service, registry=registry)
        return None
