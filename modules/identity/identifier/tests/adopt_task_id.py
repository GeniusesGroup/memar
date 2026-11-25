# For license and copyright information please see the LEGAL file in the code repository

import unittest

from modules.identity.identifier.adopt import adopt_earlier, adopt_task_id, _former_task_clock
from modules.identity.identifier.errors.invalid_value import Identifier_Error_InvalidValue
from modules.identity.identifier.readable import encode_readable

BUDGET_SECONDS = 15
TIER = "unit"
TASK_ID = "20261102-T135935Z-15004"
EARLIER_ID = "20261102-T135934Z-99999"
LATER_ID = "20261107-T065221Z-00001"


class AdoptTaskId(unittest.TestCase):
    def test_civil_folder_id_adopts_its_former_clock(self):
        found = adopt_task_id(TASK_ID)
        earlier = _former_task_clock(TASK_ID)
        self.assertEqual(len(found), 16)
        self.assertEqual(earlier[6] >> 4, 7)
        self.assertEqual(found, adopt_earlier(earlier))
        self.assertTrue(encode_readable(found).startswith("20261102-T135935."))

    def test_older_folder_forms_keep_their_time(self):
        self.assertTrue(encode_readable(adopt_task_id("20261013T190845Z-23368-0")).startswith("20261013-T190845."))
        self.assertTrue(encode_readable(adopt_task_id("20261013-T190845Z-23368-0")).startswith("20261013-T190845."))
        self.assertTrue(encode_readable(adopt_task_id("34852-18dc8080b906c944-0")).startswith("20261008-T082722."))
        self.assertTrue(encode_readable(adopt_task_id("36512-18dc82c1f91379a4")).startswith("20261008-T090841."))
        self.assertNotEqual(adopt_task_id("20261013-T190845Z-23368-0"), adopt_task_id("20261013-T190845Z-23368-1"))

    def test_same_text_same_identifier(self):
        self.assertEqual(adopt_task_id(TASK_ID), adopt_task_id(TASK_ID))

    def test_earlier_sorts_before_later(self):
        self.assertLess(adopt_task_id(EARLIER_ID), adopt_task_id(TASK_ID))
        self.assertLess(adopt_task_id(TASK_ID), adopt_task_id(LATER_ID))

    def test_not_a_folder_id_is_refused(self):
        for spelling in ("T1", "", TASK_ID.lower(), "20261102-T135935Z"):
            with self.assertRaises(Identifier_Error_InvalidValue):
                adopt_task_id(spelling)
