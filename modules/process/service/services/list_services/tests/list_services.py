#!/usr/bin/env python3
# For license and copyright information please see the LEGAL file in the code repository
from __future__ import annotations

from importlib import import_module
import sys
import unittest
from pathlib import Path
TESTS = Path(__file__).resolve().parent
ROOT = next(p for p in TESTS.parents if (p / 'modules').is_dir())
sys.path.insert(0, str(ROOT))
from modules.process.scheduler.primitive.weight import Weight_Normal
sys.dont_write_bytecode = True
_m = import_module('modules.process.service.services.list_services.list_services')


class ListServices(unittest.TestCase):

    def test_registry_pagination_and_service_handlers(self) -> None:
        registry = import_module('modules.process.service.services.register-service.registry').Registry()

        class Service:
            def __init__(self, identifier):
                self.identifier = identifier

            def GetWeight(self):
                return Weight_Normal

            def GetServiceIdentifier(self):
                return self.identifier

        for identifier in ('a', 'b', 'c'):
            registry.register(Service(identifier))
        service = _m.List_Services(registry, 'response-type', 'codec', lambda ids, offset: (ids, offset))
        page, error = service.Invoke(_m.ListServicesRequest(2, 0))
        self.assertIsNone(error)
        self.assertEqual(page.GetFields(), (('a', 'b'), 2))
        page, error = service.HandleIncoming(object(), _m.ListServicesRequest(2, 2))
        self.assertIsNone(error)
        self.assertEqual(page.GetFields(), (('c',), None))
        self.assertEqual(page.GetType(), 'response-type')
        self.assertEqual(page.GetCodec(), 'codec')
        self.assertIsInstance(service.Invoke(_m.ListServicesRequest(0, 0))[1], ValueError)

    def test_pages(self) -> None:
        page = _m.list_services(('a', 'b', 'c'), _m.ListServicesRequest(limit=2, offset=0))
        self.assertEqual(page.service_ids, ('a', 'b'))
        self.assertTrue(page.has_more)


if __name__ == '__main__':
    unittest.main()
