# For license and copyright information please see the LEGAL file in the code repository

import unittest

from modules.identity.identifier.errors.invalid_value import Identifier_Error_InvalidValue
from modules.identity.identifier.errors.value import Identifier_Error_InvalidBytes
from modules.identity.identifier.readable import encode_readable
from modules.identity.identifier.spelling import fresh, is_text, parse, read_stored, specimen, text

BUDGET_SECONDS = 15
TIER = "unit"


class Spelling(unittest.TestCase):
    def test_the_stored_spelling_exposes_the_identifier_coordinate_and_discriminator(self):
        raw = bytes.fromhex("18df5dca41797118a0e2ab43ef3da0ab")
        canonical = "20261017-T162459.980001560Z-A0E2AB43EF3DA0AB"
        self.assertEqual(text(raw), canonical)
        self.assertEqual(parse(canonical), raw)

    def test_a_text_that_is_not_that_spelling_is_refused(self):
        self.assertFalse(is_text("not-an-identifier"))
        for former in (
            "01900000-0000-7000-8000-00000000000a",
            "0190000000007000800000000000000a",
            "{01900000-0000-7000-8000-00000000000a}",
            "urn:uuid:01900000-0000-7000-8000-00000000000a",
        ):
            self.assertFalse(is_text(former))
            with self.assertRaises(Identifier_Error_InvalidValue):
                parse(former)
        with self.assertRaises(Identifier_Error_InvalidValue):
            parse("not-an-identifier")
        with self.assertRaises(Identifier_Error_InvalidBytes):
            text(b"short")

    def test_the_stored_reader_converts_the_former_spelling_without_changing_bytes(self):
        former = "18ec86a2-67b7-c060-1a7a-f67b3db2a080"
        canonical = "20261129-T131943.496904800Z-1A7AF67B3DB2A080"
        raw = bytes.fromhex(former.replace("-", ""))
        self.assertEqual(read_stored(former), raw)
        self.assertEqual(text(read_stored(former)), canonical)
        self.assertEqual(read_stored(canonical), raw)
        with self.assertRaises(Identifier_Error_InvalidValue):
            parse(former)

    def test_a_fresh_identifier_carries_an_issuance_time_and_a_specimen_is_stable(self):
        made = fresh()
        self.assertEqual(len(made), 16)
        self.assertNotEqual(fresh(), made)
        one = specimen(1)
        self.assertEqual(specimen(1), one)
        self.assertNotEqual(specimen(2), one)
        self.assertTrue(encode_readable(one).startswith("20260101-T000000."))
