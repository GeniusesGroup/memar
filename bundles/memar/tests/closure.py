#!/usr/bin/env python3
# For license and copyright information please see the LEGAL file in the code repository
from __future__ import annotations
from importlib import import_module
import subprocess
import sys
import unittest
from pathlib import Path
TESTS = Path(__file__).resolve().parent
TOP = next(p for p in TESTS.parents if p.name == 'bundles').parent
sys.path.insert(0, str(TOP / 'bundles' / 'memar' / 'services')); sys.path.insert(1, str(TOP))
sys.dont_write_bytecode = True
BUDGET_SECONDS = 30
bundle_modules = import_module('modules.computer.software.edges.manifest.services.bundle_modules')
PROBE = '''
import os, runpy, sys
top = {top!r}
sys.path[:0] = [top, top + '/bundles/memar_adaptor/cli', top + '/bundles/memar', top + '/bundles/memar/services']
sys.argv = ['memar', '--help']
router = __import__('bundles.memar_adaptor.cli.router', fromlist=['x'])
router.assemble(router.services())
for name in ('bundles.memar_adaptor.mcp.services._tools', 'bundles.memar_adaptor.mcp.services.serve', 'resident.services.serve', 'bundles.memar_adaptor.cli.handler', 'bundles.memar_adaptor.mcp.handler'):
    __import__(name)
for name, module in sorted(sys.modules.items()):
    file = getattr(module, '__file__', None)
    if file and os.path.abspath(file).startswith(top + os.sep) and name not in ('__main__', 'closure_probe') and os.sep + 'temp' + os.sep not in file:
        print(name)
'''

class Closure(unittest.TestCase):

    def test_a_run_loads_no_module_the_bundle_does_not_name(self) -> None:
        run = subprocess.run([sys.executable, '-c', PROBE.format(top=str(TOP))], capture_output=True, text=True, timeout=BUDGET_SECONDS)
        self.assertEqual(run.returncode, 0, run.stderr[-800:])
        declared = set(bundle_modules.modules_of(TOP / 'bundles' / 'memar'))
        release = import_module('bundles.memar.targets.python.release')
        declared.update(release.dynamic_imports(TOP))
        loaded = set(run.stdout.split())
        self.assertEqual(sorted(loaded - declared), [])

if __name__ == '__main__':
    unittest.main()
