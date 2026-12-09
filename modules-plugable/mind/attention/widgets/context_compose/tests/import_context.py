#!/usr/bin/env python3
# For license and copyright information please see the LEGAL file in the code repository
import os
from pathlib import Path
import subprocess
import sys
import unittest

BUDGET_SECONDS = 20
TOP = next(p for p in Path(__file__).resolve().parents if (p / 'modules-plugable').is_dir() and (p / 'bundles').is_dir())


class ImportContext(unittest.TestCase):
    def test_context_and_task_ensure_can_be_imported(self):
        paths = (TOP, TOP / 'bundles' / 'memar' / 'services', TOP / 'bundles' / 'memar')
        environment = dict(os.environ, PYTHONPATH=os.pathsep.join(str(p) for p in paths))
        code = "from importlib import import_module; m = import_module('modules-plugable.management.agency.widgets.context_compose.context_compose'); import_module('modules-plugable.management.task.services.new'); print(m.SKILL_FILE)"
        result = subprocess.run([sys.executable, '-c', code], cwd=TOP, env=environment, capture_output=True, text=True, timeout=BUDGET_SECONDS)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout.strip(), '.agents/skills/memar/SKILL.md')


if __name__ == '__main__':
    unittest.main(verbosity=2)
