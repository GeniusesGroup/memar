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
sys.dont_write_bytecode = True
_m = import_module('modules.process.service.services.list_services.list_services')


class ListServices(unittest.TestCase):

    def test_pages(self) -> None:
        page = _m.list_services(('a', 'b', 'c'), _m.ListServicesRequest(limit=2, offset=0))
        self.assertEqual(page.service_ids, ('a', 'b'))
        self.assertTrue(page.has_more)


if __name__ == '__main__':
    unittest.main()
