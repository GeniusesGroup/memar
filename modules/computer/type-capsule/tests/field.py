# For license and copyright information please see the LEGAL file in the code repository
from __future__ import annotations
import sys
import unittest
from importlib import import_module
from pathlib import Path

TESTS = Path(__file__).resolve().parent
TOP = next(p for p in TESTS.parents if (p / 'modules-plugable').is_dir() and (p / 'bundles').is_dir())
sys.path.insert(0, str(TOP))
sys.dont_write_bytecode = True

BUDGET_SECONDS = 30

field_mod = import_module('modules.computer.capsule.field')
LimitToUseBy = field_mod.LimitToUseBy
ImmediateComposer = field_mod.ImmediateComposer
Unrestricted = field_mod.Unrestricted


class CapsuleAuthorization(unittest.TestCase):

    def test_authorization_policies(self) -> None:
        limited = LimitToUseBy(allowed_types=('TcpSocket',))
        self.assertEqual(limited.allowed_types(), ('TcpSocket',))
        self.assertIsInstance(ImmediateComposer(), ImmediateComposer)
        self.assertIsInstance(Unrestricted(), Unrestricted)

    def test_module_has_no_argparse(self) -> None:
        text = Path(field_mod.__file__).read_text(encoding='utf-8')
        self.assertNotIn('argparse', text)
        self.assertNotIn('add_argument', text)


if __name__ == '__main__':
    unittest.main()
