#!/usr/bin/env python3
# For license and copyright information please see the LEGAL file in the code repository
from __future__ import annotations


import sys
import unittest
from importlib import import_module
from pathlib import Path


TOP = next(path for path in Path(__file__).resolve().parents if (path / 'modules').is_dir())
sys.path.insert(0, str(TOP))
from modules.process.scheduler.primitive.weight import Weight_Normal
sys.dont_write_bytecode = True

Registry = import_module('modules.process.service.services.register-service.registry').Registry
Service_Registration = import_module(
    'modules.process.service.services.register-service.registration'
).Service_Registration
get_service_module = import_module('modules.process.service.services.get-service.get_service')
Get_Service = get_service_module.Get_Service
Get_Service_Response = get_service_module.Get_Service_Response


class TypeValue:
    def __init__(self, value: bytes) -> None:
        self.value = value

    def GetTypeIdentifier(self):
        return self.value


class Service:
    def __init__(self, identifier: bytes) -> None:
        self.identifier = identifier
        self.do_calls = 0

    def GetServiceIdentifier(self):
        return self.identifier

    def GetTypeIdentifier(self):
        return self.identifier

    def GetWeight(self):
        return Weight_Normal

    def GetActionType(self):
        return 'read'

    def Invoke(self, request):
        self.do_calls += 1
        return request, None


class Request:
    def __init__(self, identifier) -> None:
        self.identifier = identifier

    def GetServiceIdentifier(self):
        return self.identifier


class GetServiceTests(unittest.TestCase):
    def setUp(self):
        self.registry = Registry()
        self.identifier = b'S' * 16
        self.service = Service(self.identifier)
        self.registration = Service_Registration(
            self.identifier, 'read', TypeValue(b'Q' * 16),
            TypeValue(b'P' * 16), TypeValue(b'E' * 16),
        )
        self.registry.register_typed(self.registration, self.service)
        self.response_type = TypeValue(b'R' * 16)
        self.codec = object()
        self.api = Get_Service(self.registry, self.response_type, self.codec, lambda service, registration: (service, registration))

    def test_returns_service_and_matching_metadata_from_one_registration(self):
        result, error = self.api.Invoke(Request(self.identifier))
        self.assertIsNone(error)
        self.assertIs(result.GetType(), self.response_type)
        self.assertIs(result.GetCodec(), self.codec)

        self.assertIsInstance(result, Get_Service_Response)
        self.assertIs(result.GetService(), self.service)
        self.assertEqual(result.GetServiceRegistration().GetServiceIdentifier(), self.identifier)
        self.assertEqual(result.GetServiceRegistration().GetActionType(), 'read')
        self.assertEqual(result.GetServiceRegistration().GetRequestType().GetTypeIdentifier(), b'Q' * 16)
        self.assertEqual(result.GetServiceRegistration().GetResponseType().GetTypeIdentifier(), b'P' * 16)
        self.assertEqual(result.GetServiceRegistration().GetErrorType().GetTypeIdentifier(), b'E' * 16)
        self.assertEqual(self.service.do_calls, 0)

    def test_service_returns_typed_response_and_error_channel(self):
        service = self.api
        response, error = service.Invoke(Request(self.identifier))

        self.assertIsNone(error)
        self.assertIs(response.GetService(), self.service)
        self.assertIs(response.GetServiceRegistration(), get_service_module.get_service(
            self.identifier, registry=self.registry)[1])
        processed, error = service.HandleIncoming(object(), Request(self.identifier))
        self.assertIsNone(error)
        self.assertIs(processed.GetService(), self.service)

        response, error = service.Invoke(Request(b'X' * 16))
        self.assertIsNone(response)
        self.assertIsInstance(error, LookupError)

    def test_untyped_legacy_entry_is_not_a_typed_get_service_result(self):
        legacy = Service(b'L' * 16)
        self.registry.register(legacy)

        with self.assertRaises(LookupError):
            get_service_module.get_service(b'L' * 16, registry=self.registry)
        self.assertIs(self.registry.get_by_id(b'L' * 16), legacy)

    def test_missing_identifier_and_malformed_request_fail_through_error_channel(self):
        service = self.api
        response, error = service.Invoke(Request(''))

        self.assertIsNone(response)
        self.assertIsInstance(error, ValueError)

        response, error = service.Invoke(object())
        self.assertIsNone(response)
        self.assertIsInstance(error, TypeError)


if __name__ == '__main__':
    unittest.main()
