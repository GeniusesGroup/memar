#!/usr/bin/env python3
# For license and copyright information please see the LEGAL file in the code repository

import sys
import unittest
from importlib import import_module
from pathlib import Path

BUDGET_SECONDS = 10

ROOT = next(p for p in Path(__file__).resolve().parents if (p / 'modules').is_dir())
sys.path.insert(0, str(ROOT))
sys.dont_write_bytecode = True
from modules.process.scheduler.primitive.weight import Weight_Normal

Registry = import_module('modules.process.service.services.register-service.registry').Registry
Delete_Service = import_module('modules.process.service.services.delete-service.delete_service').Delete_Service


class Service:
    def GetServiceIdentifier(self):
        return 'target'

    def GetWeight(self):
        return Weight_Normal


class Request:
    def GetServiceIdentifier(self):
        return 'target'


class DeleteServiceTests(unittest.TestCase):
    def setUp(self):
        self.registry = Registry()
        self.target = Service()
        self.registry.register(self.target)

    def test_process_removes_the_selected_service(self):
        service = Delete_Service(self.registry, 'response-type', 'codec', lambda: {})
        response, error = service.HandleIncoming(object(), Request())
        self.assertIsNone(error)
        self.assertEqual(response.GetType(), 'response-type')
        self.assertIsNone(self.registry.get_by_id('target'))
        self.assertIsInstance(service.Invoke(Request())[1], LookupError)

    def test_missing_composition_does_not_remove_service(self):
        service = Delete_Service(self.registry)
        self.assertIsInstance(service.Invoke(Request())[1], ValueError)
        self.assertIs(self.registry.get_by_id('target'), self.target)


if __name__ == '__main__':
    unittest.main()
