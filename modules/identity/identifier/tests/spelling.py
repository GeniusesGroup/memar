# For license and copyright information please see the LEGAL file in the code repository

import unittest

from modules.identity.identifier.errors.invalid_value import Identifier_Error_InvalidValue
from modules.identity.identifier.errors.value import Identifier_Error_InvalidBytes
from modules.identity.identifier.readable import encode_readable
from modules.identity.identifier.spelling import fresh, is_text, parse, specimen, text

BUDGET_SECONDS = 15
TIER = "unit"


class Spelling(unittest.TestCase):
    def test_the_stored_spelling_is_sixteen_bytes_in_groups(self):
        raw = bytes.fromhex("0190000000007000800000000000000a")
        self.assertEqual(text(raw), "01900000-0000-7000-8000-00000000000a")
        self.assertEqual(parse("01900000-0000-7000-8000-00000000000a"), raw)
        self.assertEqual(parse("0190000000007000800000000000000A"), raw)
        self.assertEqual(parse("{01900000-0000-7000-8000-00000000000a}"), raw)
        self.assertEqual(parse("urn:uuid:01900000-0000-7000-8000-00000000000a"), raw)

    def test_a_text_that_is_not_that_spelling_is_refused(self):
        self.assertFalse(is_text("not-an-identifier"))
        self.assertFalse(is_text("01900000-00007000-8000-00000000000a"))
        with self.assertRaises(Identifier_Error_InvalidValue):
            parse("not-an-identifier")
        with self.assertRaises(Identifier_Error_InvalidBytes):
            text(b"short")

    def test_a_fresh_identifier_carries_an_issuance_time_and_a_specimen_is_stable(self):
        made = fresh()
        self.assertEqual(len(made), 16)
        self.assertNotEqual(fresh(), made)
        one = specimen(1)
        self.assertEqual(specimen(1), one)
        self.assertNotEqual(specimen(2), one)
        self.assertTrue(encode_readable(one).startswith("20260101-T000000."))
