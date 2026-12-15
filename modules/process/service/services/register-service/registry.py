#!/usr/bin/env python3
# For license and copyright information please see the LEGAL file in the code repository

from __future__ import annotations

from copy import deepcopy
from dataclasses import dataclass
from threading import RLock


@dataclass
class _RegisteredService:
    service: object
    metadata: object | None
    identifier: object


@dataclass(frozen=True)
class _Registration_Metadata:
    service_identifier: object
    action_type: object
    request_type: object
    response_type: object
    error_type: object

    def GetServiceIdentifier(self):
        return deepcopy(self.service_identifier)

    def GetActionType(self):
        return deepcopy(self.action_type)

    def GetRequestType(self):
        return deepcopy(self.request_type)

    def GetResponseType(self):
        return deepcopy(self.response_type)

    def GetErrorType(self):
        return deepcopy(self.error_type)


class Registry:
    """One Process table for registering and retrieving Services and their metadata."""

    def __init__(self) -> None:
        self._order: list[_RegisteredService] = []
        self._lock = RLock()

    def register(self, service_or_metadata: object, service: object | None = None) -> None:
        if service is not None:
            return self.register_typed(service_or_metadata, service)
        identifier = _operation_id(service_or_metadata)
        if not identifier:
            raise ValueError('service does not provide an operation id')
        self._add(_RegisteredService(service_or_metadata, None, identifier))

    def register_typed(self, metadata: object, service: object) -> None:
        values = tuple(_metadata_value(metadata, getter, field) for getter, field in (
            ('GetServiceIdentifier', 'service_identifier'),
            ('GetActionType', 'action_type'),
            ('GetRequestType', 'request_type'),
            ('GetResponseType', 'response_type'),
            ('GetErrorType', 'error_type'),
        ))
        if any(value is None for value in values):
            raise ValueError('Service_Registration metadata must be complete')
        try:
            snapshot = _Registration_Metadata(*(deepcopy(value) for value in values))
        except Exception as error:
            raise ValueError(f'Service_Registration metadata cannot be copied: {error}') from error
        service_identifier = _service_identity(service)
        if service_identifier is None or not _identifiers_equivalent(snapshot.service_identifier, service_identifier):
            raise ValueError('Service_Identifier must identify the registered Service')
        service_action = _service_action(service)
        if service_action is None or not _actions_match(snapshot.action_type, service_action):
            raise ValueError('registered ActionType must match the Service')
        self._add(_RegisteredService(service, snapshot, snapshot.service_identifier))

    def _add(self, entry: _RegisteredService) -> None:
        with self._lock:
            if self._find_entry(entry.identifier) is not None:
                raise ValueError(f'Service identifier {entry.identifier!r} is already registered')
            self._order.append(entry)

    def delete(self, service: object) -> None:
        with self._lock:
            self._order = [entry for entry in self._order if entry.service is not service]

    def get_by_id(self, service_identifier: object) -> object | None:
        with self._lock:
            entry = self._find_entry(service_identifier)
            return entry.service if entry is not None else None

    def get_registration_by_id(self, service_identifier: object) -> object | None:
        with self._lock:
            entry = self._find_entry(service_identifier)
            return entry.metadata if entry is not None else None

    def get_registered_by_id(self, service_identifier: object) -> tuple[object, object] | None:
        """Return one typed registration's Service and metadata from the same locked entry."""
        with self._lock:
            entry = self._find_entry(service_identifier)
            if entry is None or entry.metadata is None:
                return None
            return entry.service, entry.metadata

    def services(self) -> list[object]:
        with self._lock:
            return [entry.service for entry in self._order]

    def identifiers_page(self, offset: int, limit: int) -> tuple[object, ...]:
        """Return a snapshot of registered identifiers in registration order."""
        with self._lock:
            return tuple(deepcopy(entry.identifier) for entry in self._order[offset:offset + limit])

    def _find_entry(self, service_identifier: object) -> _RegisteredService | None:
        for entry in self._order:
            if _identifiers_equivalent(entry.identifier, service_identifier):
                return entry
        return None


class _Registration_View:
    """Registration capability over the authoritative Process Registry."""

    __slots__ = ('__registry',)

    def __init__(self, registry: Registry) -> None:
        self.__registry = registry

    def register(self, metadata: object, service: object):
        try:
            self.__registry.register_typed(metadata, service)
        except (TypeError, ValueError) as error:
            return error
        return None

    def unregister(self, service_identifier: object):
        with self.__registry._lock:
            entry = self.__registry._find_entry(service_identifier)
            if entry is None or entry.metadata is None:
                return LookupError(f'no typed Service registration for {service_identifier!r}')
            self.__registry._order = [item for item in self.__registry._order if item is not entry]
        return None


def _operation_id(service: object):
    value = getattr(service, 'operation_id', None)
    value = value() if callable(value) else value
    return value if isinstance(value, (str, bytes)) else str(value) if value is not None else ''


def _service_identity(service: object):
    getter = getattr(service, 'GetTypeIdentifier', None)
    if callable(getter):
        return getter()
    return _operation_id(service) or None


def _service_action(service: object):
    getter = getattr(service, 'GetActionType', None)
    if callable(getter):
        return getter()
    value = getattr(service, 'action_type', None)
    return value() if callable(value) else value


def _metadata_value(metadata: object | None, getter_name: str, attribute_name: str):
    getter = getattr(metadata, getter_name, None)
    if callable(getter):
        return getter()
    value = getattr(metadata, attribute_name, None)
    return value() if callable(value) else value


def _identifier_value(value: object):
    if isinstance(value, (str, bytes)):
        return value
    for name in ('GetTypeIdentifier', 'get_type_identifier'):
        getter = getattr(value, name, None)
        if callable(getter):
            return _identifier_value(getter())
    return value


def _identifiers_equivalent(left: object, right: object) -> bool:
    equivalence = getattr(left, 'Equivalence', None) or getattr(left, 'equivalence', None)
    if callable(equivalence):
        try:
            answer = equivalence(right)
            if isinstance(answer, tuple):
                answer = answer[0]
            return answer is True
        except Exception:
            return False
    equivalence = getattr(right, 'Equivalence', None) or getattr(right, 'equivalence', None)
    if callable(equivalence):
        try:
            answer = equivalence(left)
            if isinstance(answer, tuple):
                answer = answer[0]
            return answer is True
        except Exception:
            return False
    return _identifier_value(left) == _identifier_value(right)


def _actions_match(expected: object, actual: object) -> bool:
    check = getattr(expected, 'Check', None) or getattr(expected, 'check', None)
    if callable(check):
        try:
            answer = check(actual)
            return answer is True or (isinstance(answer, tuple) and answer[0] is True)
        except Exception:
            return False
    return expected == actual
