# For license and copyright information please see the LEGAL file in the code repository
import unittest
from importlib import import_module

upgrade = import_module('bundles.khayyam.services.rename.upgrade_service_handlers')


class HandlerUpgradeTests(unittest.TestCase):
    def test_service_methods_and_reviewed_calls(self):
        source = 'class S:\n    def Do(self, req):\n        return "Do"\n    def Process(self, socket, req):\n        return self.Do(req)\n'
        result = upgrade.upgrade_python(source, reviewed=True)
        self.assertIn('def Invoke(self, req)', result)
        self.assertIn('def HandleIncoming(self, socket, req)', result)
        self.assertIn('self.Invoke(req)', result)
        self.assertIn('"Do"', result)
        self.assertEqual(upgrade.upgrade_python(result, reviewed=True), result)

    def test_legacy_lowercase_service_entry_preserves_arguments(self):
        source = "class Set_Priority:\n    def do(self, *, thing=None):\n        return thing\n"
        result = upgrade.upgrade_python(source, reviewed=True)
        self.assertIn("def Invoke(self, *, thing=None)", result)
        self.assertEqual(upgrade.upgrade_python(result, reviewed=True), result)

    def test_unreviewed_python_is_unchanged(self):
        source = 'class Worker:\n    def Process(self):\n        return self.Do()\n'
        self.assertEqual(upgrade.upgrade_python(source), source)

    def test_khayyam_only_rewrites_service_owners(self):
        source = 'tp Service in "modules/process/service/protocol/service.kh"\ntp S ab { Service }\ntp Do mt (S) (req) (res, err)\ntp Do mt (Text) () ()\n'
        result = upgrade.upgrade_khayyam(source)
        self.assertIn('tp Invoke mt (S)', result)
        self.assertIn('tp Do mt (Text)', result)


if __name__ == '__main__':
    unittest.main()
