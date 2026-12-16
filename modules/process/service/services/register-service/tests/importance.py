# For license and copyright information please see the LEGAL file in the code repository
import sys
import unittest
from pathlib import Path

TOP = next(path for path in Path(__file__).resolve().parents if (path / 'modules').is_dir())
sys.path.insert(0, str(TOP))
from importlib import import_module

from modules.process.scheduler.primitive.invocation import current_weight, invoke_service
from modules.process.scheduler.primitive.weight import Weight_Normal, Weight_Low

Registry = import_module("modules.process.service.services.register-service.registry").Registry
Registration = import_module("modules.process.service.services.register-service.registration").Service_Registration


class Service:
    def __init__(self, weight):
        self.weight = weight

    def GetServiceIdentifier(self):
        return "example"

    def GetActionType(self):
        return "read"

    def GetWeight(self):
        return self.weight

    def Invoke(self, request):
        return current_weight(), None


class ImportanceTests(unittest.TestCase):
    def test_registration_requires_matching_weight(self):
        registry = Registry()
        metadata = Registration("example", "read", "request", "response", "error", Weight_Low)
        with self.assertRaises(ValueError):
            registry.register_typed(metadata, Service(Weight_Normal))
        service = Service(Weight_Low)
        registry.register_typed(metadata, service)
        self.assertEqual(registry.get_registration_by_id("example").GetWeight(), Weight_Low)
        self.assertEqual(invoke_service(service, None, weight=metadata.GetWeight()), (Weight_Low, None))
        service.weight = Weight_Normal
        with self.assertRaises(ValueError):
            invoke_service(service, None, weight=metadata.GetWeight())

    def test_untyped_registration_requires_a_declared_weight(self):
        class Missing:
            def GetServiceIdentifier(self):
                return "missing"

        with self.assertRaises((ValueError, TypeError)):
            Registry().register(Missing())


if __name__ == "__main__":
    unittest.main()
