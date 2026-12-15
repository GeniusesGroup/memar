# For license and copyright information please see the LEGAL file in the code repository
import re
import unittest
from pathlib import Path

PROTOCOL = Path(__file__).resolve().parents[1]


class BranchContractTests(unittest.TestCase):
    def test_each_branch_accepts_a_scope_and_exposes_branch_failure(self):
        for name in ('OnAbsent', 'OnPresent', 'OnFailure', 'OnSuccess'):
            with self.subTest(name=name):
                filename = re.sub(r'(?<!^)(?=[A-Z])', '-', name).lower() + '.kh'
                source = (PROTOCOL / filename).read_text(encoding='utf-8')
                self.assertRegex(source, rf'tp {name} ab\b')
                self.assertRegex(source, rf'tp {name} mt \({name}\) \(Scope\) \(Error\)')
                self.assertIn('modules/math/type-scope/protocol/scope.kh', source)
                self.assertIn('modules/process/error/protocol/error.kh', source)


if __name__ == '__main__':
    unittest.main()
