# For license and copyright information please see the LEGAL file in the code repository

"""Tests for khayyam_source: python -m unittest discover -s tests"""

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))
sys.dont_write_bytecode = True

from failures import SourceFailure
from khayyam_source import parse_khayyam_source


class TypeDeclarations(unittest.TestCase):
    """Type imports use `tp name in`; Variable Types use the `tp name vr { Parent }` role."""

    def refuse(self, source: str) -> str:
        with self.assertRaises(SourceFailure) as caught:
            parse_khayyam_source("page.kh", source)
        return str(caught.exception)

    def test_a_variable_type_import_is_a_type_import(self):
        # The line as this repository writes it: the address is the URI a rule
        # states (`bundles/khayyam/rules/import-address/`), the path of the file
        # the name is declared in, and `modules/lib/process/command/path.kh`
        # declares a Type. `in` is a keyword and `main.kh` writes no
        # other token between it and the quoted address.
        declarations = parse_khayyam_source(
            "page.kh", 'tp cwd in "modules/lib/process/command/path.kh"\n'
        )
        self.assertEqual(len(declarations), 1)
        inclusion = declarations[0]
        self.assertEqual(inclusion.kind, "in")
        self.assertEqual(inclusion.name, "cwd")
        self.assertEqual(inclusion.line, 1)
        self.assertEqual(inclusion.composition, ["modules/lib/process/command/path.kh"])
        self.assertNotEqual(inclusion.kind, "vr")

    def test_reading_goes_on_after_a_type_import(self):
        # An inclusion is a declaration, so the file is not read as though it
        # ended there: the typed variable after it is still a typed variable.
        declarations = parse_khayyam_source(
            "page.kh",
            'tp cwd in "modules/lib/process/command/path.kh"\n'
            "tp ed vr { String }\n"
            "tp Page ab\n",
        )
        self.assertEqual(
            [(entry.kind, entry.name, entry.composition) for entry in declarations],
            [
                ("in", "cwd", ["modules/lib/process/command/path.kh"]),
                ("vr", "ed", ["String"]),
                ("ab", "Page", []),
            ],
        )

    def test_the_address_is_a_uri_and_not_a_plain_value(self):
        # The language states the address as a URI and leaves what a URI may
        # look like to the resolver, so a bare name is not one and the reader
        # says so where the address stands -- the same refusal a type inclusion
        # gets, at its own line.
        self.assertEqual(
            self.refuse("tp MaxTimeout in bare\n"), "page.kh:1: import path must be a string"
        )
        self.assertEqual(
            self.refuse("tp MaxTimeout in\n"), "page.kh:1: import path must be a string"
        )
        self.assertEqual(
            self.refuse('tp MaxTimeout in a.b\n'), "page.kh:1: import path must be a string"
        )
        # A name is a name and not a keyword: `in` names the inclusion, and the
        # frontend refuses a keyword in a name's place as `keyword-as-identifier`.
        self.assertEqual(
            self.refuse('tp in "modules/a/b.kh"\n'), "page.kh:1: expected a name"
        )
        # A declaration occupies one line and the line's break ends it
        # (`modules-plugable/mind/language/programming/khayyam/khayyam.md`, Declaration separator), so nothing may
        # follow the address on that line.
        self.assertEqual(
            self.refuse('tp cwd in "modules/lib/process/command/path.kh" extra\n'),
            "page.kh:1: expected a declaration separator, got 'extra'",
        )


if __name__ == "__main__":
    unittest.main()
