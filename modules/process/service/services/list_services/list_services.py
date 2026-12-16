#!/usr/bin/env python3
# For license and copyright information please see the LEGAL file in the code repository
"""List_Services returns a page of registered Service identifiers."""

from __future__ import annotations

from modules.process.scheduler.primitive.invocation import service_invocation
from modules.process.scheduler.primitive.weight import Weight_Normal

from dataclasses import dataclass
from importlib import import_module

DEFAULT_LIMIT = 20
MAX_LIMIT = 50
SERVICE_IDENTIFIER = 'list-services'


@dataclass(frozen=True)
class ListServicesRequest:
    limit: int = DEFAULT_LIMIT
    offset: int = 0

    def Get__Limit(self):
        return self.limit

    def Get__Offset(self):
        return self.offset


@dataclass(frozen=True)
class ListServicesPage:
    service_ids: tuple[object, ...]
    has_more: bool
    next_offset: int

    def GetServiceIdentifiers(self):
        return self.service_ids

    def Get__Offset(self):
        return self.next_offset if self.has_more else None


@dataclass(frozen=True)
class List_Services_Response:
    response_type: object
    codec: object
    fields: object
    page: ListServicesPage

    def GetTypeIdentifier(self):
        getter = getattr(self.response_type, 'GetTypeIdentifier', None)
        return getter() if callable(getter) else getattr(self.response_type, 'type_id', self.response_type)

    def GetType(self):
        return self.response_type

    def GetCodec(self):
        return self.codec

    def GetFields(self):
        return self.fields

    def GetServiceIdentifiers(self):
        return self.page.GetServiceIdentifiers()

    def Get__Offset(self):
        return self.page.Get__Offset()


def list_services(ids: tuple[object, ...], request: ListServicesRequest) -> ListServicesPage:
    limit = min(max(0, request.limit), MAX_LIMIT)
    start = max(0, request.offset)
    end = start + limit
    page = ids[start:end]
    has_more = limit > 0 and end < len(ids)
    return ListServicesPage(page, has_more, end if has_more else start + len(page))


def list_registered_services(request: ListServicesRequest, registry=None) -> ListServicesPage:
    store = registry
    if store is None:
        store = import_module('modules.process.service.services.register-service.composition').process_services()
    ids = tuple(store.identifiers_page(max(0, request.offset), min(max(0, request.limit), MAX_LIMIT) + 1))
    limit = min(max(0, request.limit), MAX_LIMIT)
    offset = max(0, request.offset)
    return ListServicesPage(ids[:limit], limit > 0 and len(ids) > limit, offset + min(limit, len(ids)))


class List_Services:

    def __init__(self, registry=None, response_type=None, response_codec=None, response_fields=None) -> None:
        self.registry = registry
        self.response_type = response_type
        self.response_codec = response_codec
        self.response_fields = response_fields

    def GetServiceIdentifier(self):
        return SERVICE_IDENTIFIER

    def summary(self) -> str:
        return 'List Services'

    def GetTypeIdentifier(self):
        return SERVICE_IDENTIFIER

    def GetActionType(self) -> str:
        return 'read'

    def GetWeight(self):
        return Weight_Normal

    @service_invocation
    def Invoke(self, request: object):
        if self.response_type is None or self.response_codec is None or not callable(self.response_fields):
            return None, ValueError('List_Services requires its Response Type, Codec, and Fields composition')
        try:
            limit = request.Get__Limit()
            offset = request.Get__Offset()
            if type(limit) is not int or type(offset) is not int or limit < 1 or offset < 0:
                return None, ValueError('List_Services requires a positive limit and nonnegative offset')
            page = list_registered_services(ListServicesRequest(limit, offset), self.registry)
            fields = self.response_fields(page.GetServiceIdentifiers(), page.Get__Offset())
            return List_Services_Response(self.response_type, self.response_codec, fields, page), None
        except (AttributeError, LookupError, TypeError, ValueError) as failure:
            return None, failure

    def HandleIncoming(self, socket: object, request: object):
        del socket
        return self.Invoke(request)
