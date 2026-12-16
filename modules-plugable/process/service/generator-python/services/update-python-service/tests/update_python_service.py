#!/usr/bin/env python3
# For license and copyright information please see the LEGAL file in the code repository
from __future__ import annotations

TIER = 'unit'
BUDGET_SECONDS = 30

import sys
import unittest
from importlib import import_module
from pathlib import Path

TOP = next(path for path in Path(__file__).resolve().parents if (path / 'modules').is_dir())
sys.path.insert(0, str(TOP))
sys.dont_write_bytecode = True

_service = import_module(
    'modules-plugable.process.service.generator-python.services.update-python-service.update_python_service'
)
Update_Python_Service = _service.Update_Python_Service


class Request:

    def __init__(self, source: str, class_name: str, methods: tuple[str, ...]) -> None:
        self.source = source
        self.class_name = class_name
        self.methods = methods

    def GetPythonSource(self) -> str:
        return self.source

    def GetPythonClassName(self) -> str:
        return self.class_name

    def GetRequiredPythonMethodDeclarations(self) -> tuple[str, ...]:
        return self.methods


class UpdatePythonService(unittest.TestCase):

    def setUp(self) -> None:
        self.service = Update_Python_Service()

    def update(self, source: str, methods: tuple[str, ...], class_name: str = 'Example'):
        return self.service.Invoke(Request(source, class_name, methods))

    def test_adds_missing_method_with_supplied_default_body(self) -> None:
        source = 'class Example:\n    pass\n'
        declaration = 'def GetName(self) -> str:\n    return \'\'\n'

        response, error = self.update(source, (declaration,))

        self.assertIsNone(error)
        self.assertEqual(response.GetUpdatedPythonSource(),
                         'class Example:\n    pass\n    def GetName(self) -> str:\n        return \'\'\n')

    def test_adds_process_error_detail_methods_to_error_class(self) -> None:
        class_name = 'Error_Service_NotFound'
        source = f'class {class_name}(Exception):\n    pass\n'
        declarations = (
            "def Domain(self) -> str:\n    return ''\n",
            "def Summary(self) -> str:\n    return ''\n",
            "def Overview(self) -> str:\n    return ''\n",
            "def UserActionNote(self) -> str:\n    return ''\n",
            "def DevActionNote(self) -> str:\n    return ''\n",
        )

        response, error = self.update(source, declarations, class_name=class_name)

        self.assertIsNone(error)
        updated = response.GetUpdatedPythonSource()
        for method in ('Domain', 'Summary', 'Overview', 'UserActionNote', 'DevActionNote'):
            with self.subTest(method=method):
                self.assertIn(f'def {method}(self) -> str:', updated)

    def test_inserts_method_into_tab_indented_class(self) -> None:
        source = 'class Example:\n\tpass\n'
        declaration = 'def GetName(self) -> str:\n    return \'\'\n'

        response, error = self.update(source, (declaration,))

        self.assertIsNone(error)
        self.assertEqual(response.GetUpdatedPythonSource(),
                         'class Example:\n\tpass\n\tdef GetName(self) -> str:\n\t    return \'\'\n')

    def test_inserts_into_single_line_class(self) -> None:
        source = 'class Example: pass\n'
        declaration = 'def GetName(self) -> str:\n    return \'\'\n'

        response, error = self.update(source, (declaration,))

        self.assertIsNone(error)
        self.assertEqual(response.GetUpdatedPythonSource(),
                         'class Example:\n    pass\n    def GetName(self) -> str:\n        return \'\'\n')

    def test_preserves_nested_class_indentation(self) -> None:
        source = 'class Outer:\n    class Example:\n        pass\n'
        declaration = 'def GetName(self) -> str:\n    return \'\'\n'

        response, error = self.update(source, (declaration,))

        self.assertIsNone(error)
        self.assertEqual(response.GetUpdatedPythonSource(),
                         'class Outer:\n    class Example:\n        pass\n        def GetName(self) -> str:\n            return \'\'\n')

    def test_preserves_existing_implementation_when_signature_matches(self) -> None:
        source = 'class Example:\n    def GetName(self) -> str:\n        return "real value"\n'
        declaration = 'def GetName(self) -> str:\n    return \'\'\n'

        response, error = self.update(source, (declaration,))

        self.assertIsNone(error)
        self.assertEqual(response.GetUpdatedPythonSource(), source)

    def test_is_idempotent(self) -> None:
        source = 'class Example:\n    pass\n'
        declaration = 'def GetName(self) -> str:\n    return \'\'\n'
        first, error = self.update(source, (declaration,))
        self.assertIsNone(error)

        second, error = self.update(first.GetUpdatedPythonSource(), (declaration,))

        self.assertIsNone(error)
        self.assertEqual(second.GetUpdatedPythonSource(), first.GetUpdatedPythonSource())

    def test_refuses_incompatible_existing_method_without_changing_source(self) -> None:
        source = 'class Example:\n    def GetName(self, value: str) -> str:\n        return value\n'
        declaration = 'def GetName(self) -> str:\n    return \'\'\n'

        response, error = self.update(source, (declaration,))

        self.assertIsNone(response)
        self.assertEqual(error.code, 'InvalidMethodDeclaration')

    def test_refuses_non_plain_or_non_instance_existing_methods(self) -> None:
        methods = (
            '@staticmethod\ndef GetName() -> str:\n    return "x"\n',
            '@classmethod\ndef GetName(cls) -> str:\n    return "x"\n',
            '@decorator\ndef GetName(self) -> str:\n    return "x"\n',
            'async def GetName(self) -> str:\n    return "x"\n',
            'def GetName() -> str:\n    return "x"\n',
        )
        required = 'def GetName(self) -> str:\n    return \'\'\n'

        for existing in methods:
            with self.subTest(existing=existing):
                source = 'class Example:\n' + '\n'.join('    ' + line if line else ''
                                                         for line in existing.splitlines()) + '\n'
                response, error = self.update(source, (required,))
                self.assertIsNone(response)
                self.assertEqual(error.code, 'InvalidMethodDeclaration')

    def test_refuses_malformed_source_and_missing_target_class(self) -> None:
        declaration = 'def GetName(self) -> str:\n    return \'\'\n'

        response, error = self.update('class Example(\n', (declaration,))
        self.assertIsNone(response)
        self.assertEqual(error.code, 'InvalidSource')

        response, error = self.update('class Other:\n    pass\n', (declaration,))
        self.assertIsNone(response)
        self.assertEqual(error.code, 'InvalidTarget')

        response, error = self.update('class Example:\n    pass\n', (declaration,), class_name=object())
        self.assertIsNone(response)
        self.assertEqual(error.code, 'InvalidTarget')


    def test_service_invocation_preserves_importance_and_is_idempotent(self):
        source = "from __future__ import annotations\n\nclass Example:\n    def Invoke(self, request):\n        return request\n"
        first, error = self.update(source, ())
        self.assertIsNone(error)
        updated = first.GetUpdatedPythonSource()
        self.assertIn("def GetWeight(self):", updated)
        self.assertIn("@service_invocation", updated)
        self.assertIn("return Weight_Normal", updated)
        second, error = self.update(updated, ())
        self.assertIsNone(error)
        self.assertEqual(second.GetUpdatedPythonSource(), updated)

    def test_service_preserves_custom_weight(self):
        source = "class Example:\n    def GetWeight(self):\n        return 9\n    def Invoke(self, request):\n        return request\n"
        response, error = self.update(source, ())
        self.assertIsNone(error)
        self.assertIn("return 9", response.GetUpdatedPythonSource())
        self.assertNotIn("return Weight_Normal", response.GetUpdatedPythonSource())

if __name__ == '__main__':
    unittest.main()
