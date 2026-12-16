#!/usr/bin/env python3
# For license and copyright information please see the LEGAL file in the code repository
from __future__ import annotations

TIER = 'unit'
BUDGET_SECONDS = 60
import sys
import unittest
from importlib import import_module
from pathlib import Path

TOP = next(p for p in Path(__file__).resolve().parents if (p / 'modules').is_dir())
sys.path.insert(0, str(TOP))
from modules.process.scheduler.primitive.weight import Weight_Normal
sys.dont_write_bytecode = True

Registry = import_module('modules.process.service.services.register-service.registry').Registry
get_service = import_module(
    'modules.process.service.services.get-service.get_service'
).get_service
delete_service = import_module(
    'modules.process.service.services.delete-service.delete_service'
).delete_service
Register_Service = import_module(
    'modules.process.service.services.register-service.register_service'
).Register_Service
Register_Service_Response = import_module(
    'modules.process.service.services.register-service.register_service'
).Register_Service_Response


def configured_register_service(registry, response_type=None):
    codec = object()
    fields = lambda service_identifier: {'service_identifier': service_identifier}
    return Register_Service(registry=registry, response_type=response_type or TypeValue(b'R' * 16),
                            response_codec=codec, response_fields=fields), codec


class TypeValue:

    def __init__(self, type_id: bytes) -> None:
        self.type_id = type_id

    def GetTypeIdentifier(self) -> bytes:
        return self.type_id


class Registration:

    def __init__(self, service_identifier: bytes) -> None:
        self.service_identifier = service_identifier
        self.action_type = 'read'
        self.request_type = TypeValue(b'Q' * 16)
        self.response_type = TypeValue(b'P' * 16)
        self.error_type = TypeValue(b'E' * 16)

    def GetServiceIdentifier(self):
        return self.service_identifier

    def GetWeight(self):
        return Weight_Normal

    def GetActionType(self):
        return self.action_type

    def GetRequestType(self):
        return self.request_type

    def GetResponseType(self):
        return self.response_type

    def GetErrorType(self):
        return self.error_type


class RegisterRequest:

    def __init__(self, service, registration) -> None:
        self.service = service
        self.registration = registration

    def GetService(self):
        return self.service

    def GetServiceRegistration(self):
        return self.registration


class _Face:
    def __init__(self, service_identifier: str) -> None:
        self._service_identifier = service_identifier
        self.calls = 0

    def GetServiceIdentifier(self) -> str:
        return self._service_identifier

    def GetTypeIdentifier(self):
        return self._service_identifier

    def GetWeight(self):
        return Weight_Normal

    def GetActionType(self):
        return 'read'

    def Invoke(self, request):
        self.calls += 1
        return type('Response', (), {'GetTypeIdentifier': lambda _self: b'P' * 16})(), None


class Faces(unittest.TestCase):

    def test_register_get_delete_round_trip(self) -> None:
        store = Registry()
        face = _Face('op-a')
        store.register(face)
        # Untyped compatibility entries remain available through the low-level registry;
        # Get_Service exposes only the complete typed registration detail.
        self.assertIs(store.get_by_id('op-a'), face)
        with self.assertRaises(LookupError):
            get_service('op-a', registry=store)
        self.assertEqual(face.calls, 0)
        delete_service('op-a', registry=store)
        with self.assertRaises(LookupError):
            get_service('op-a', registry=store)

    def test_registration_service_requires_explicit_metadata_and_binds_registry_entry(self) -> None:
        store = Registry()
        service_id = b'S' * 16
        service = _Face(service_id)
        metadata = Registration(service_id)

        response_type = TypeValue(b'R' * 16)
        registrar, codec = configured_register_service(store, response_type)
        response, error = registrar.Invoke(
            RegisterRequest(service, metadata))

        self.assertIsNone(error)
        self.assertIsInstance(response, Register_Service_Response)
        self.assertEqual(response.GetTypeIdentifier(), b'R' * 16)
        self.assertIs(response.GetType(), response_type)
        self.assertIs(response.GetCodec(), codec)
        self.assertEqual(response.GetFields(), {'service_identifier': service_id})
        self.assertEqual(response.GetServiceIdentifier(), service_id)
        registered = store.get_registration_by_id(service_id)
        self.assertIsNotNone(registered)
        self.assertEqual(registered.GetServiceIdentifier(), service_id)

    def test_selected_registration_uses_a_stable_metadata_snapshot(self) -> None:
        store = Registry()
        service_id = b'S' * 16
        service = _Face(service_id)
        metadata = Registration(service_id)
        request_type = metadata.GetRequestType()
        response_type = metadata.GetResponseType()

        registrar, _ = configured_register_service(store)
        response, error = registrar.Invoke(
            RegisterRequest(service, metadata))
        self.assertIsNone(error)
        selected = store.get_registration_by_id(service_id)
        self.assertIsNotNone(selected)

        metadata.service_identifier = b'X' * 16
        metadata.action_type = 'write'
        metadata.request_type.type_id = b'Y' * 16
        metadata.response_type.type_id = b'Z' * 16
        metadata.error_type.type_id = b'W' * 16

        self.assertEqual(selected.GetServiceIdentifier(), service_id)
        self.assertEqual(selected.GetActionType(), 'read')
        self.assertEqual(selected.GetRequestType().GetTypeIdentifier(), b'Q' * 16)
        self.assertEqual(selected.GetResponseType().GetTypeIdentifier(), b'P' * 16)
        self.assertEqual(selected.GetErrorType().GetTypeIdentifier(), b'E' * 16)

    def test_register_service_rejects_missing_registration_metadata(self) -> None:
        store = Registry()
        _, error = Register_Service(registry=store).Invoke(RegisterRequest(_Face('missing-registration'), None))
        self.assertIsNotNone(error)
        self.assertIsNone(store.get_by_id('missing-registration'))

    def test_registration_service_requires_its_response_type_at_composition(self) -> None:
        store = Registry()
        service_id = b'S' * 16
        _, error = Register_Service(registry=store).Invoke(
            RegisterRequest(_Face(service_id), Registration(service_id)))
        self.assertIsInstance(error, ValueError)
        self.assertIsNone(store.get_by_id(service_id))

    def test_duplicate_service_identifier_is_refused_without_replacing_registration(self) -> None:
        store = Registry()
        service_id = b'S' * 16
        first = _Face(service_id)
        second = _Face(service_id)
        metadata = Registration(service_id)

        registrar, _ = configured_register_service(store)
        _, error = registrar.Invoke(RegisterRequest(first, metadata))
        self.assertIsNone(error)
        registrar, _ = configured_register_service(store)
        _, error = registrar.Invoke(RegisterRequest(second, metadata))

        self.assertIsNotNone(error)
        self.assertIs(store.get_by_id(service_id), first)


if __name__ == '__main__':
    unittest.main()
