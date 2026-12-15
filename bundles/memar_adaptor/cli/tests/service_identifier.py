#!/usr/bin/env python3
# For license and copyright information please see the LEGAL file in the code repository

TIER = 'unit'
BUDGET_SECONDS = 30
import sys
import unittest
from pathlib import Path
from importlib import import_module
from types import SimpleNamespace
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / 'bundles' / 'memar' / 'services'))
cli = import_module('bundles.memar_adaptor.cli.service')


class Service:
    def GetServiceIdentifier(self):
        return 'service-identifier'

    @property
    def operation_id(self):
        raise AssertionError('Service identity must use its observer')

    def summary(self):
        return 'Example'


class Registry:
    def services(self):
        return [Service()]

    def get_by_id(self, identifier):
        return None


class ServiceIdentifierTests(unittest.TestCase):
    def test_help_reads_the_service_observer(self):
        self.assertEqual(cli._help_lines(Registry()), 'Example: service-identifier')

    def test_missing_service_lists_identifiers_through_the_observer(self):
        def fail(message):
            raise ValueError(message)

        with patch.object(cli, 'process_services', return_value=Registry()), patch.object(cli, 'fail', side_effect=fail):
            with self.assertRaisesRegex(ValueError, 'known: service-identifier'):
                cli.run(SimpleNamespace(service_id='missing'))


if __name__ == '__main__':
    unittest.main()
