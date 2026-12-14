#!/usr/bin/env python3
# For license and copyright information please see the LEGAL file in the code repository
"""List_Services — paginated Service_Identifier values only (no Service detail)."""
from __future__ import annotations
from dataclasses import dataclass
from importlib import import_module

DEFAULT_LIMIT = 20
MAX_LIMIT = 50
SERVICE_IDENTIFIER = 'list-services'


@dataclass(frozen=True)
class ListServicesRequest:
    limit: int = DEFAULT_LIMIT
    offset: int = 0


@dataclass(frozen=True)
class ListServicesPage:
    service_ids: tuple[str, ...]
    has_more: bool
    next_offset: int


def _clamp_limit(limit: int) -> int:
    if limit < 1:
        return 0
    return min(limit, MAX_LIMIT)


def _operation_id(service: object) -> str:
    if hasattr(service, 'operation_id'):
        value = service.operation_id
        return str(value() if callable(value) else value)
    return ''


def list_services(ids: tuple[str, ...], request: ListServicesRequest) -> ListServicesPage:
    limit = _clamp_limit(request.limit)
    if limit < 1:
        return ListServicesPage((), False, request.offset)
    start = max(0, request.offset)
    end = start + limit
    page = ids[start:end]
    has_more = end < len(ids)
    return ListServicesPage(page, has_more, end if has_more else start + len(page))


def list_registered_services(request: ListServicesRequest, registry=None) -> ListServicesPage:
    store = registry
    if store is None:
        store = import_module('modules.process.service.services.register-service.composition').process_services()
    ids = tuple(_operation_id(s) for s in store.services() if _operation_id(s))
    return list_services(ids, request)


class List_Services:

    def operation_id(self) -> str:
        return SERVICE_IDENTIFIER

    def summary(self) -> str:
        return 'List Services'

    def do(self, *, limit: int = DEFAULT_LIMIT, offset: int = 0, registry=None):
        return list_registered_services(ListServicesRequest(limit=limit, offset=offset), registry=registry)
