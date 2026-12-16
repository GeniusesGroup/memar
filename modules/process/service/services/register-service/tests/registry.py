#!/usr/bin/env python3
# For license and copyright information please see the LEGAL file in the code repository
from __future__ import annotations

TIER = 'unit'
import sys
import unittest
from importlib import import_module
from pathlib import Path

TESTS = Path(__file__).resolve().parent
TOP = next(p for p in TESTS.parents if (p / 'modules-plugable').is_dir() and (p / 'bundles').is_dir())
sys.path.insert(0, str(TOP / 'bundles' / 'memar' / 'services'))
sys.path.insert(1, str(TOP / 'bundles' / 'memar'))
sys.path.insert(2, str(TOP))
from modules.process.scheduler.primitive.weight import Weight_Normal
sys.dont_write_bytecode = True

BUDGET_SECONDS = 30

services_mod = import_module('modules.process.service.services.register-service.registry')
Registry = services_mod.Registry


class _Face:

    def __init__(self, service_identifier: str, summary: str = '') -> None:
        self._service_identifier = service_identifier
        self._summary = summary
        self.calls: list[dict] = []

    def GetWeight(self):
        return Weight_Normal

    def GetServiceIdentifier(self) -> str:
        return self._service_identifier

    def summary(self) -> str:
        return self._summary

    def Invoke(self, **request):
        self.calls.append(request)
        return request.get('thing')


class RegistryTests(unittest.TestCase):

    def test_register_then_get_by_id_and_list(self) -> None:
        pool = Registry()
        one = _Face('20081220-T142218.247303441Z-1111111111111111', 'first')
        two = _Face('20471210-T044436.494606882Z-2222222222222222', 'second')
        pool.register(one)
        pool.register(two)
        self.assertIs(pool.get_by_id(two.GetServiceIdentifier()), two)
        self.assertEqual(pool.services(), [one, two])

    def test_registration_requires_the_service_identifier_observer(self) -> None:
        class TypeOnly:
            service_identifier = 'field'

            def GetTypeIdentifier(self):
                return 'type'

        pool = Registry()
        with self.assertRaises(ValueError):
            pool.register(TypeOnly())
        self.assertIsNone(pool.get_by_id('type'))
        self.assertIsNone(pool.get_by_id('field'))

    def test_get_by_id_miss_is_none(self) -> None:
        pool = Registry()
        self.assertIsNone(pool.get_by_id('19700101-T000000.000000000Z-0000000000000000'))

    def test_register_refuses_empty_service_identifier(self) -> None:
        pool = Registry()
        with self.assertRaises(ValueError):
            pool.register(_Face(''))

    def test_register_refuses_duplicate_service_identifier(self) -> None:
        pool = Registry()
        pool.register(_Face('23590914-T234302.759369932Z-DDDDEEEEEEEEEEEE'))
        with self.assertRaises(ValueError):
            pool.register(_Face('23590914-T234302.759369932Z-DDDDEEEEEEEEEEEE'))

    def test_delete_removes_by_id(self) -> None:
        pool = Registry()
        face = _Face('23590914-T234302.759369932Z-DDDDEEEEEEEEEEEE')
        pool.register(face)
        pool.delete(face)
        self.assertIsNone(pool.get_by_id(face.GetServiceIdentifier()))
        self.assertEqual(pool.services(), [])


if __name__ == '__main__':
    unittest.main()
