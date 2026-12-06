#!/usr/bin/env python3
# For license and copyright information please see the LEGAL file in the code repository
from __future__ import annotations
import sys
import unittest
from importlib import import_module
from pathlib import Path

TOP = next(p for p in Path(__file__).resolve().parents if (p / 'modules').is_dir())
sys.path.insert(0, str(TOP))
sys.dont_write_bytecode = True

Registry = import_module('modules.process.service.primitive.registry').Registry
register_service = import_module(
    'modules.process.service.services.register-service.register_service'
).register_service
get_service = import_module(
    'modules.process.service.services.get-service.get_service'
).get_service
delete_service = import_module(
    'modules.process.service.services.delete-service.delete_service'
).delete_service


class _Face:
    def __init__(self, operation_id: str) -> None:
        self._operation_id = operation_id

    def operation_id(self) -> str:
        return self._operation_id


class Faces(unittest.TestCase):

    def test_register_get_delete_round_trip(self) -> None:
        store = Registry()
        face = _Face('op-a')
        register_service(face, registry=store)
        self.assertIs(get_service('op-a', registry=store), face)
        delete_service('op-a', registry=store)
        with self.assertRaises(LookupError):
            get_service('op-a', registry=store)


if __name__ == '__main__':
    unittest.main()
