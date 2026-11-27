#!/usr/bin/env python3
# For license and copyright information please see the LEGAL file in the code repository

"""Unit tests for update's structured view of installed-copy status."""
from __future__ import annotations
TIER = 'unit'
BUDGET_SECONDS = 20
import sys
from pathlib import Path
TOP = next(parent for parent in Path(__file__).resolve().parents if (parent / 'modules-plugable').is_dir())
sys.path[:0] = [str(TOP), str(TOP / 'bundles' / 'memar'), str(TOP / 'bundles' / 'memar' / 'services')]
from importlib import import_module
import unittest
import unittest.mock

apps = import_module('bundles.memar.services.install.services.apps')
apps_mcp = import_module('bundles.memar.services.install.services.apps_mcp')
copies = import_module('bundles.memar.services.update.services.copies')

class StatusLines(unittest.TestCase):

    def test_skill_status_lines_are_values_from_the_layer(self) -> None:
        source = Path('checkout/.agents/skills/memar')
        destination = Path('agent/Memar')
        with unittest.mock.patch.object(apps, 'stale_copies', return_value=[destination]):
            lines = apps.stale_lines(source)
        self.assertEqual(lines, [f'stale: the Memar skill at {destination} is not the pointer the checkout would write; refresh with: {apps.REFRESH}'])

    def test_mcp_status_lines_are_values_from_the_layer(self) -> None:
        setting = Path('agent/settings.json')
        with unittest.mock.patch.object(apps_mcp, 'stale_settings', return_value=[setting]):
            lines = apps_mcp.stale_lines()
        self.assertEqual(lines, [f'stale: the MCP server in {setting} is not the command the checkout would register; refresh with: {apps_mcp.REFRESH}'])

if __name__ == '__main__':
    unittest.main(verbosity=2)
