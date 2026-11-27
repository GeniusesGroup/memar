#!/usr/bin/env python3
# For license and copyright information please see the LEGAL file in the code repository
from __future__ import annotations
import importlib.machinery
import importlib.util
import sys
import unittest
from pathlib import Path
TESTS = Path(__file__).resolve().parent
TOP = next(p for p in TESTS.parents if p.name == 'bundles').parent
sys.path.insert(0, str(TOP / 'bundles' / 'memar' / 'services')); sys.path.insert(1, str(TOP))
sys.dont_write_bytecode = True
BUDGET_SECONDS = 30

class ServerEntry(unittest.TestCase):

    def test_a_child_the_server_starts_is_the_server_program_given_words(self) -> None:
        """A worker or a record write the server starts runs a verb in place, so it is this program given the words, never the small client, which would ask the server it is part of."""
        path = TOP / 'bundles' / 'memar' / 'memar'
        loader = importlib.machinery.SourceFileLoader('server_entry_test', str(path))
        module = importlib.util.module_from_spec(importlib.util.spec_from_loader(loader.name, loader))
        loader.exec_module(module)
        command = module.own_program()
        self.assertEqual(Path(command[-1]), TOP / 'bundles' / 'memar' / 'memar')
        location = importlib.import_module('bundles.memar.services.location.memar_location')
        self.assertEqual(location.program(), command)

if __name__ == '__main__':
    unittest.main()
