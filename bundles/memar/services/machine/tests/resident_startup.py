#!/usr/bin/env python3
# For license and copyright information please see the LEGAL file in the code repository
"""Tests for the installed resident's per-user startup launcher."""
from __future__ import annotations
TIER = 'system'
BUDGET_SECONDS = 30
import sys
import unittest
from pathlib import Path
TESTS = Path(__file__).resolve().parent
TOP = next(p for p in TESTS.parents if (p / 'bundles' / 'memar' / 'manifest.yaml').is_file())
SCRIPTS = TOP / 'bundles' / 'memar' / 'services'
sys.path.insert(0, str(SCRIPTS))
sys.path.insert(1, str(TOP))
sys.dont_write_bytecode = True
from machine import resident_startup

class Launcher(unittest.TestCase):
    def test_uses_the_stable_launcher_at_the_application_root(self) -> None:
        root = Path('application-root')
        expected = root / ('memar.cmd' if sys.platform == 'win32' else 'memar')
        self.assertEqual(resident_startup._launcher(root), expected)

if __name__ == '__main__':
    unittest.main(verbosity=2)
