#!/usr/bin/env python3
# For license and copyright information please see the LEGAL file in the code repository
from __future__ import annotations
TIER = 'unit'
BUDGET_SECONDS = 60
import sys
import unittest
from importlib import import_module
from pathlib import Path
from unittest import mock
TESTS = Path(__file__).resolve().parent
TOP = next(p for p in TESTS.parents if (p / 'modules-plugable').is_dir() and (p / 'bundles').is_dir())
sys.path.insert(0, str(TOP / 'bundles' / 'memar' / 'services'))
sys.path.insert(1, str(TOP / 'bundles' / 'memar'))
sys.path.insert(2, str(TOP))
sys.dont_write_bytecode = True
composition = import_module('modules.process.service.services.register-service.composition')
_m_memory = import_module('bundles.memar.services.memory.memory')
SET_STATUS = import_module('modules-plugable.knowledge.label.status.services.set-status.set_status').SERVICE_SET
READ_STATUS = import_module('modules-plugable.knowledge.label.status.services.read-status.read_status').SERVICE_READ
SET_PRIORITY = import_module('modules-plugable.identity.thing.priority.services.set-priority.set_priority').SERVICE_IDENTIFIER
READ_PRIORITY = import_module('modules-plugable.identity.thing.priority.services.read-priority.read_priority').SERVICE_IDENTIFIER
ATTACH_LABEL = import_module('modules-plugable.knowledge.label.services.attach-label-service.attach_label_service').SERVICE_IDENTIFIER
READ_LABELS = import_module('modules-plugable.knowledge.label.services.read-labels-service.read_labels_service').SERVICE_IDENTIFIER
MIGRATE_STATUS = import_module('modules-plugable.management.task.widgets.migrate_status.migrate_status').SERVICE_IDENTIFIER
ALL = (SET_STATUS, READ_STATUS, SET_PRIORITY, READ_PRIORITY, ATTACH_LABEL, READ_LABELS, MIGRATE_STATUS)


class Registered(unittest.TestCase):

    def setUp(self) -> None:
        composition.reset_for_tests()
        self.addCleanup(composition.reset_for_tests)

    def test_the_default_registry_holds_every_service_the_migration_calls_and_the_migrator(self) -> None:
        registry = composition.process_services()
        for service_id in ALL:
            with self.subTest(service_id=service_id):
                held = registry.get_by_id(service_id)
                self.assertIsNotNone(held)
                self.assertEqual(held.GetServiceIdentifier(), service_id)

    def test_every_one_of_them_takes_the_thing_and_the_project(self) -> None:
        registry = composition.process_services()
        for service_id in ALL:
            with self.subTest(service_id=service_id):
                self.assertTrue(callable(getattr(registry.get_by_id(service_id), 'Invoke', None)))

    def test_registering_opens_no_graph(self) -> None:
        with mock.patch.object(_m_memory, 'open_graph', side_effect=AssertionError('a graph was opened at registration')):
            registry = composition.process_services()
        type_service = import_module('modules.math.type.services.put-type-is.put_type_is')
        self.assertIsNone(registry.get_by_id(type_service.SERVICE_IDENTIFIER))


if __name__ == '__main__':
    unittest.main()
