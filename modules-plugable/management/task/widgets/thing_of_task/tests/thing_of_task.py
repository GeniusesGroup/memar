#!/usr/bin/env python3
# For license and copyright information please see the LEGAL file in the code repository
from __future__ import annotations
TIER = 'unit'
BUDGET_SECONDS = 30
import sys
import unittest
import uuid
from datetime import datetime, timezone
from importlib import import_module
from pathlib import Path
from unittest import mock
TESTS = Path(__file__).resolve().parent
TOP = next(p for p in TESTS.parents if (p / 'modules-plugable').is_dir() and (p / 'bundles').is_dir())
sys.path.insert(0, str(TOP / 'bundles' / 'memar' / 'services'))
sys.path.insert(1, str(TOP / 'bundles' / 'memar'))
sys.path.insert(2, str(TOP))
sys.dont_write_bytecode = True
widget = import_module('modules-plugable.management.task.widgets.thing_of_task.thing_of_task')
bytes_of = widget.bytes_of
NotATaskId = widget.NotATaskId
TASK = '20261102-T135935Z-00001'
MISSING = '20261102-T135935Z-00004'
TASK_ID = '20261102-T135935Z-15004'
OTHER_ID = '20261102-T135935Z-15005'
EARLIER_ID = '20261102-T135934Z-99999'
LATER_ID = '20261107-T065221Z-00001'


def present(task):
    return task == TASK


class BytesOf(unittest.TestCase):

    def test_sixteen_bytes_uuidv7_layout(self) -> None:
        found = bytes_of(TASK_ID)
        self.assertEqual(len(found), 16)
        self.assertEqual(found[6] >> 4, 7)
        self.assertEqual(found[8] >> 6, 0b10)

    def test_time_bytes_match_utc_in_text(self) -> None:
        wanted = int(datetime(2026, 11, 2, 13, 59, 35, tzinfo=timezone.utc).timestamp()) * 1000
        self.assertEqual(int.from_bytes(bytes_of(TASK_ID)[:6], 'big'), wanted)

    def test_same_text_same_id(self) -> None:
        self.assertEqual(bytes_of(TASK_ID), bytes_of(TASK_ID))

    def test_earlier_sorts_before_later(self) -> None:
        self.assertLess(bytes_of(EARLIER_ID), bytes_of(TASK_ID))
        self.assertLess(bytes_of(TASK_ID), bytes_of(LATER_ID))

    def test_not_a_task_id_refused(self) -> None:
        for text in ('T1', '', TASK_ID.lower(), '20261102-T135935Z'):
            with self.assertRaises(NotATaskId):
                bytes_of(text)


class ThingOfTask(unittest.TestCase):

    def test_project_records_are_read_from_the_named_project(self) -> None:
        store = import_module('bundles.memar_adaptor.git.services.task_store')
        project = Path('C:/project')
        with mock.patch.object(store, 'tree', return_value={'task.yaml': b'title: test\n'}) as tree:
            self.assertEqual(uuid.UUID(widget.open(TASK, project)).bytes, bytes_of(TASK))
        tree.assert_called_once_with(TASK, project)

    def opened(self, task, project=None):
        with mock.patch.object(widget, 'is_task_folder', side_effect=present), mock.patch.object(widget, 'has_plan', side_effect=present):
            return widget.open(task, project)

    def test_it_gives_the_thing_id_of_the_task_as_the_text_of_a_uuid(self) -> None:
        text = self.opened(TASK)
        self.assertEqual(uuid.UUID(text).bytes, bytes_of(TASK))

    def test_a_task_that_is_not_there_is_refused_and_no_id_is_given(self) -> None:
        with self.assertRaises(SystemExit) as raised:
            self.opened(MISSING)
        self.assertIn(f'no task {MISSING}', str(raised.exception.code))

    def test_a_task_with_a_folder_and_no_plan_is_refused(self) -> None:
        with mock.patch.object(widget, 'is_task_folder', return_value=True), mock.patch.object(widget, 'has_plan', return_value=False):
            with self.assertRaises(SystemExit):
                widget.open(TASK, None)

    def test_an_empty_task_is_refused(self) -> None:
        with self.assertRaises(SystemExit):
            self.opened('')


if __name__ == '__main__':
    unittest.main()
