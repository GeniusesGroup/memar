# For license and copyright information please see the LEGAL file in the code repository

import unittest
import uuid
from datetime import datetime, timezone

from modules.identity.identifier import adopt as _adopt
from modules.identity.identifier.adopt import adopt_earlier, adopt_issued, adopt_name
from modules.identity.identifier.readable import decode_readable, encode_readable
from modules.identity.identifier.errors.invalid_value import Identifier_Error_InvalidValue
from modules.identity.identifier.errors.value import Identifier_Error_InvalidBytes
BUDGET_SECONDS = 15
TIER = "unit"
COST = {"subprocesses": 0, "writes_files": False, "clock_waits": False}
SUBJECT = "Earlier 16-byte identities adopt the Memar identifier layout"
CONTRACT = "modules/identity/identifier/protocol/identifier.eng.kh"

TASK_UUID7 = uuid.UUID("01a1d8d9-19c8-70a1-b71d-17600d329de3").bytes
CURRENT_IDENTIFIER_WITH_UUID7_BITS = bytes.fromhex("18df5dca41797118a0e2ab43ef3da0ab")


class AdoptEarlier(unittest.TestCase):
    def test_a_uuid7_keeps_its_clock_and_its_tail(self):
        adopted = adopt_earlier(TASK_UUID7)
        text = encode_readable(adopted)
        self.assertEqual(len(text), 44)
        self.assertTrue(text.startswith("20261114-T065749."))
        self.assertEqual(decode_readable(text), adopted)
        milliseconds = int.from_bytes(TASK_UUID7[:6], "big")
        coordinate = int.from_bytes(adopted[:8], "big")
        self.assertEqual(coordinate // 1000000, milliseconds)
        self.assertEqual(coordinate % 1000000, int.from_bytes(TASK_UUID7[6:8], "big") & 0x0FFF)
        self.assertEqual(adopted[8:], TASK_UUID7[8:])

    def test_a_value_without_a_uuid7_clock_needs_an_issuance_time(self):
        opaque = uuid.uuid5(uuid.NAMESPACE_URL, "memar://modules-plugable/management/task/relation/has_task").bytes
        with self.assertRaises(Identifier_Error_InvalidValue):
            adopt_earlier(opaque)

    def test_uuid5_names_take_the_file_time_and_do_not_share_one_stamp(self):
        early = datetime(2026, 11, 1, 19, 18, 6, tzinfo=timezone.utc)
        later = datetime(2026, 11, 12, 13, 15, 13, tzinfo=timezone.utc)
        first = adopt_name("memar://modules-plugable/computer/memory/store/graph/side/slot", early)
        second = adopt_name("memar://modules-plugable/computer/memory/store/graph/side/to", early)
        other = adopt_name("memar://modules-plugable/identity/thing/priority/relation/priority", later)
        self.assertTrue(encode_readable(first).startswith("20261101-T191806."))
        self.assertTrue(encode_readable(other).startswith("20261112-T131513."))
        self.assertNotEqual(first, second)
        self.assertNotEqual(encode_readable(first), encode_readable(second))
        self.assertEqual(decode_readable(encode_readable(first)), first)
        self.assertEqual(first[8:], uuid.uuid5(uuid.NAMESPACE_URL, "memar://modules-plugable/computer/memory/store/graph/side/slot").bytes[8:])

    def test_a_uuid7_passed_with_a_file_time_keeps_the_uuid7_clock(self):
        issued = datetime(2020, 1, 1, tzinfo=timezone.utc)
        self.assertEqual(adopt_issued(TASK_UUID7, issued), adopt_earlier(TASK_UUID7))

    def test_the_stringer_still_refuses_to_guess_an_older_spelling(self):
        for spelling in ("20261114-T065749Z-15728", "01a1d8d9-19c8-70a1-b71d-17600d329de3"):
            with self.assertRaises(Exception):
                decode_readable(spelling)

    def test_a_value_that_is_not_16_bytes_is_refused(self):
        with self.assertRaises(Identifier_Error_InvalidBytes):
            adopt_earlier(b"")
        with self.assertRaises(Identifier_Error_InvalidBytes):
            adopt_earlier(TASK_UUID7 + b"\x00")


class LegacyUUID7Recognition(unittest.TestCase):
    def test_recognition_adopts_legacy_uuid7_but_preserves_current_identifier_bits(self):
        self.assertEqual(_adopt.adopt_legacy_uuid7(TASK_UUID7), adopt_earlier(TASK_UUID7))
        self.assertEqual(_adopt.adopt_legacy_uuid7(CURRENT_IDENTIFIER_WITH_UUID7_BITS), CURRENT_IDENTIFIER_WITH_UUID7_BITS)
