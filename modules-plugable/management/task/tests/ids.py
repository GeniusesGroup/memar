#!/usr/bin/env python3
# For license and copyright information please see the LEGAL file in the code repository

"""Tests for the paginated listing of task ids in `modules-plugable/management/task/services/ids.py`, the rows of `ids_source.py` and the refusal of `list`.

    python modules-plugable/management/task/tests/ids.py

The subject is the answer of `ids` and the refusal `list` gives, named for the file that holds it per
[Test Naming](../../../../modules/process/test/rules/test-naming/test-naming.md),
in the `tests/` folder of the shelf that owns it per
[Test Placement](../../../../modules/process/test/rules/test-placement/test-placement.md).

The listing reads rows and nothing else, so these tests give it rows through the source's one function and touch no file, folder or branch.

What is pinned, and what each pin is for:

  Paged           A page holds at most the limit asked, newest first, ids and
                  nothing else; its token begins the next page, and the last
                  page's token is empty; the pages together are every match,
                  once each, also when a task is made between two calls.
  Narrowed        Words, label, parent and conversation each keep only what
                  they name, and together keep what all name; a status is a
                  label, and the listing has no status of its own.
  Rows            A row built from a task carries its status as a label.
  Bounded         A limit below one or above the highest, and a token that is
                  no task id, are refused with their own errors; with no limit
                  the default is taken.
  Refused         `list` returns nothing and fails with an error naming the
                  ways that find a task; `ids` given no way of narrowing fails
                  the same way, while the service pages an unnarrowed
                  listing for a widget.

Usage is the interface. Do not duplicate these recipes as prose catalogs.
"""
from __future__ import annotations
BUDGET_SECONDS = 20
from importlib import import_module
import argparse
import contextlib
import io
import sys
import unittest
import unittest.mock
from pathlib import Path
TESTS = Path(__file__).resolve().parent
SCRIPTS = next(p for p in TESTS.parents if (p / 'modules-plugable').is_dir() and (p / 'bundles').is_dir()) / 'bundles' / 'memar'
sys.path.insert(0, str(SCRIPTS))
sys.path.insert(1, str(SCRIPTS.parent.parent))
sys.dont_write_bytecode = True
from modules.knowledge.label.primitive.label import Label
task_ids = import_module('modules-plugable.management.task.services.ids')
task_source = import_module('modules-plugable.management.task.services.ids_source')
task_list = import_module('modules-plugable.management.task.services.list')
task_errors = import_module('modules-plugable.management.task.errors.errors')
IDS = [f'2026100{day}-T000000Z-1' for day in range(1, 8)]
LISTS = Label('lists', '19921203-T165528.380795402Z-8A0A0A0A0A0A0A0A')
BLOCKED = Label('Blocked', '19730921-T104728.025817088Z-8000000000000001')

class Fixture(unittest.TestCase):

    def setUp(self) -> None:
        self.rows: list = []
        patched = unittest.mock.patch.object(task_source, 'records_rows', side_effect=lambda project=None, **kwargs: list(self.rows))
        patched.start()
        self.addCleanup(patched.stop)

    def task(self, sid: str, title: str | None=None, labels: tuple=(), parent: str='', conversation: str | None=None) -> None:
        self.rows.append(task_source.TaskRow(sid, f"{sid} {title or sid} /work", labels, parent, conversation or sid))

    def make_all(self) -> None:
        for sid in IDS:
            self.task(sid)

    def page(self, **arguments):
        return task_ids.ids_page(**arguments)

    def run_cli(self, *argv: str) -> str:
        parser = argparse.ArgumentParser()
        command = task_ids.describe(parser.add_subparsers())
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            command(parser.parse_args(['ids', *argv]))
        return out.getvalue()

class Paged(Fixture):

    def test_mixed_identifier_spellings_page_in_identity_order(self) -> None:
        old = '20261117-T124949Z-1'
        adopt = import_module('modules.identity.identifier.adopt').adopt_task_id
        readable = import_module('modules.identity.identifier.readable').encode_readable
        raw = adopt(old)
        later = readable((int.from_bytes(raw[:8], 'big') + 1).to_bytes(8, 'big') + raw[8:])
        self.task(old)
        self.task(later)
        first = self.page(limit=1)
        self.assertEqual(first.ids, (later,))
        self.assertEqual(self.page(limit=1, after=first.next).ids, (old,))

    def test_readable_identifier_can_be_used_as_a_page_token(self) -> None:
        newer = '20261117-T124949.123456790Z-17BA988ED5072891'
        older = '20261117-T124949.123456789Z-17BA988ED5072891'
        self.task(newer)
        self.task(older)
        first = self.page(limit=1)
        self.assertEqual(first.next, newer)
        self.assertEqual(self.page(limit=1, after=first.next).ids, (older,))

    def test_historical_nanosecond_id_can_be_used_as_a_page_token(self) -> None:
        newer = '36512-18dc82c1f91379a4'
        older = '34852-18dc8080b906c944-0'
        self.task(newer)
        self.task(older)
        first = self.page(limit=1)
        self.assertEqual(first.next, newer)
        self.assertEqual(self.page(limit=1, after=first.next).ids, (older,))

    def test_binary_identifier_text_can_be_used_as_a_page_token(self) -> None:
        readable = import_module('modules.identity.identifier.readable')
        spelling = import_module('modules.identity.identifier.spelling')
        newer = spelling.text(readable.decode_readable('20261117-T124949.123456790Z-17BA988ED5072891'))
        older = spelling.text(readable.decode_readable('20261117-T124949.123456789Z-17BA988ED5072891'))
        self.task(newer)
        self.task(older)
        first = self.page(limit=1)
        self.assertEqual(first.next, newer)
        self.assertEqual(self.page(limit=1, after=first.next).ids, (older,))

    def test_a_returned_historical_name_can_be_used_as_a_page_token(self) -> None:
        self.task('A')
        self.task('C')
        first = self.page(limit=1)
        self.assertEqual(first.next, 'C')
        self.assertEqual(self.page(limit=1, after=first.next).ids, ('A',))

    def test_a_page_holds_at_most_the_limit_newest_first(self) -> None:
        self.make_all()
        page = self.page(limit=3)
        self.assertEqual(list(page.ids), [IDS[6], IDS[5], IDS[4]])
        self.assertEqual(page.next, IDS[4])

    def test_the_token_begins_the_next_page_and_the_last_token_is_empty(self) -> None:
        self.make_all()
        seen: list[str] = []
        token = ''
        while True:
            page = self.page(limit=3, after=token)
            seen.extend(page.ids)
            token = page.next
            if not token:
                break
        self.assertEqual(seen, list(reversed(IDS)))

    def test_a_task_made_between_two_calls_moves_no_id_from_one_page_to_the_other(self) -> None:
        self.make_all()
        first = self.page(limit=3)
        self.task('20261008-T000000Z-1')
        second = self.page(limit=3, after=first.next)
        self.assertEqual(list(second.ids), [IDS[3], IDS[2], IDS[1]])

    def test_a_page_holds_ids_and_nothing_of_a_task(self) -> None:
        self.task(IDS[0], 'A distinctive title', (BLOCKED,))
        out = self.run_cli('--label', 'blocked')
        self.assertIn(IDS[0], out)
        for detail in ('A distinctive title', 'status:', 'project:', 'path:', 'priority:', 'Blocked'):
            self.assertNotIn(detail, out)

    def test_the_cli_prints_one_id_a_line_then_the_token_of_the_next_page(self) -> None:
        self.make_all()
        lines = self.run_cli('--words', '2026', '--limit', '2').splitlines()
        self.assertEqual(lines[:2], [IDS[6], IDS[5]])
        self.assertEqual(lines[2], f'next: {IDS[5]}')
        last = self.run_cli('--words', '2026', '--limit', '100').splitlines()
        self.assertEqual(last[-1], 'next:')

class Narrowed(Fixture):

    def test_words_label_parent_and_conversation_each_keep_what_they_name(self) -> None:
        self.task(IDS[0], 'Ship the parser')
        self.task(IDS[1], 'Fix login', (BLOCKED,))
        self.task(IDS[2], 'Write docs', parent=IDS[0])
        self.task(IDS[3], 'More docs', parent=IDS[0], conversation=IDS[0])
        self.assertEqual(list(self.page(words='PARSER').ids), [IDS[0]])
        self.assertEqual(list(self.page(label='blocked').ids), [IDS[1]])
        self.assertEqual(list(self.page(parent=IDS[0]).ids), [IDS[3], IDS[2]])
        self.assertEqual(list(self.page(conversation=IDS[0]).ids), [IDS[3], IDS[0]])
        self.assertEqual(list(self.page(parent=IDS[0], words='more').ids), [IDS[3]])

    def test_a_label_keeps_the_tasks_that_carry_it_by_word_or_id(self) -> None:
        self.task(IDS[0], 'Labelled', (LISTS,))
        self.task(IDS[1], 'Plain')
        self.assertEqual(list(self.page(label='lists').ids), [IDS[0]])
        self.assertEqual(list(self.page(label=LISTS.id).ids), [IDS[0]])

class SourceCall(unittest.TestCase):

    def test_status_filter_does_not_read_unrelated_labels(self) -> None:
        project = Path('/work')
        task = task_list.Task('20261129-T082855.780691000Z-5A5CA8BCA3E7AADC', True, {'title': 'T'})
        with unittest.mock.patch.object(task_source, 'find_tasks', return_value=[task]), unittest.mock.patch.object(task_source, 'project_for', return_value=project), unittest.mock.patch.object(task_source, 'read_status_keys', return_value={task.id: 'active'}), unittest.mock.patch.object(task_source, 'read_labels', side_effect=ValueError('unreadable unrelated label')) as read:
            page = task_ids.ids_page(label='Active', project=project)
        self.assertEqual(page.ids, (task.id,))
        read.assert_not_called()

    def test_label_lookup_is_asked_for_only_when_filtering_by_label(self) -> None:
        with unittest.mock.patch.object(task_ids._m_source, "records_rows", return_value=[]) as read:
            task_ids.ids_page(conversation=IDS[0])
        self.assertFalse(read.call_args.kwargs["include_labels"])
        with unittest.mock.patch.object(task_ids._m_source, "records_rows", return_value=[]) as read:
            task_ids.ids_page(label="blocked")
        self.assertFalse(read.call_args.kwargs["include_labels"])
        with unittest.mock.patch.object(task_ids._m_source, "records_rows", return_value=[]) as read:
            task_ids.ids_page(label="lists")
        self.assertTrue(read.call_args.kwargs["include_labels"])


class Rows(unittest.TestCase):

    def test_labels_are_not_read_when_the_page_needs_only_ids(self) -> None:
        project = Path("/work")
        task = task_list.Task(IDS[0], True, {"title": "T", "project": "/work"})
        with unittest.mock.patch.object(task_source, "find_tasks", return_value=[task]), unittest.mock.patch.object(task_source, "project_for", return_value=project), unittest.mock.patch.object(task_source, "read_labels") as read:
            rows = task_source.records_rows(project=project, include_status=False, include_labels=False)
        self.assertEqual(rows[0].labels, ())
        read.assert_not_called()

    def test_explicit_project_supplies_context_when_task_has_no_project_field(self) -> None:
        project = Path('/work')
        task = task_list.Task(IDS[0], True, {'title': 'T'})
        with unittest.mock.patch.object(task_source, 'find_tasks', return_value=[task]), unittest.mock.patch.object(task_source, 'project_for', side_effect=lambda task, explicit=None: explicit), unittest.mock.patch.object(task_source, 'read_labels', return_value=(LISTS,)), unittest.mock.patch.object(task_source, 'read_status_keys', return_value={IDS[0]: 'blocked'}):
            rows = task_source.records_rows(project=project)
        self.assertEqual({held.title for held in rows[0].labels}, {'lists', 'Blocked'})

    def test_filters_before_reading_status_and_skips_it_when_not_requested(self) -> None:
        first = task_list.Task(IDS[0], True, {'title': 'Alpha', 'project': ''})
        second = task_list.Task(IDS[1], True, {'title': 'Beta', 'project': ''})
        with unittest.mock.patch.object(task_source, 'find_tasks', return_value=[first, second]), unittest.mock.patch.object(task_source, 'read_status_keys', return_value={IDS[1]: 'blocked'}) as read:
            rows = task_source.records_rows(words='beta', include_status=False)
            self.assertEqual([row.id for row in rows], [IDS[1]])
            read.assert_not_called()
            rows = task_source.records_rows(words='beta', include_status=True)
            self.assertEqual([row.id for row in rows], [IDS[1]])
            self.assertEqual(read.call_count, 1)

    def test_a_status_is_read_as_a_label(self) -> None:
        self.assertEqual([held.title for held in task_source.status_label('blocked')], ['Blocked'])
        self.assertEqual(task_source.status_label(''), ())
        self.assertEqual(task_source.status_label('no-such-status'), ())

    def test_a_row_carries_its_plans_labels_and_its_status_label(self) -> None:
        task = task_list.Task(IDS[0], True, {'title': 'T', 'project': '/work', 'labels': '  - lists(19921203-T165528.380795402Z-8A0A0A0A0A0A0A0A)'}, 'blocked')
        with unittest.mock.patch.object(task_source, 'find_tasks', return_value=[task]), unittest.mock.patch.object(task_source, 'read_status_keys', return_value={IDS[0]: 'blocked'}), unittest.mock.patch.object(task_source, 'read_labels', return_value=(LISTS,)):
            row = task_source.records_rows()[0]
        self.assertEqual(row.id, IDS[0])
        self.assertEqual({held.title for held in row.labels}, {'lists', 'Blocked'})
        self.assertIn('T', row.words)

class Bounded(Fixture):

    def test_a_limit_outside_the_bounds_is_refused(self) -> None:
        self.make_all()
        for limit in (0, -1, task_ids.LIMIT_HIGHEST + 1):
            with self.assertRaises(task_errors.Task_Error_LimitRefused):
                self.page(limit=limit)

    def test_no_limit_takes_the_default(self) -> None:
        for number in range(task_ids.LIMIT_DEFAULT + 3):
            self.task(f'20261101-T{number:06d}Z-1')
        self.assertEqual(len(self.page().ids), task_ids.LIMIT_DEFAULT)

    def test_a_token_that_is_no_task_id_is_refused(self) -> None:
        self.make_all()
        with self.assertRaises(task_errors.Task_Error_PageTokenRefused):
            self.page(after='not-a-task-id')

class Refused(Fixture):

    def test_list_fails_naming_the_ways_that_find_a_task(self) -> None:
        self.make_all()
        parser = argparse.ArgumentParser()
        command = task_list.describe(parser.add_subparsers())
        out = io.StringIO()
        with contextlib.redirect_stdout(out), self.assertRaises(SystemExit):
            command(parser.parse_args(['list']))
        self.assertEqual(out.getvalue(), '')

    def test_list_help_explains_that_unbounded_listing_is_refused(self) -> None:
        parser = argparse.ArgumentParser()
        task_list.describe(parser.add_subparsers())
        help_text = parser._subparsers._group_actions[0].choices['list'].format_help()
        self.assertIn('Unbounded task listing is refused', help_text)
        self.assertIn('memar task_ids --words W', help_text)
        self.assertIn('memar text_find --from tasks', help_text)

    def test_the_refusal_names_every_way_that_finds(self) -> None:
        message = str(task_ids.ListRefused())
        for way in ('text_find', 'task_ids', '--label', '--parent', '--conversation', 'task_claims', 'task_claim'):
            self.assertIn(way, message)
        self.assertNotIn('--status', message)

    def test_ids_has_no_status_of_its_own(self) -> None:
        parser = argparse.ArgumentParser()
        task_ids.describe(parser.add_subparsers())
        with contextlib.redirect_stderr(io.StringIO()), self.assertRaises(SystemExit):
            parser.parse_args(['ids', '--status', 'blocked'])

    def test_ids_given_no_way_of_narrowing_is_refused_and_prints_nothing(self) -> None:
        self.make_all()
        out = io.StringIO()
        with contextlib.redirect_stdout(out), self.assertRaises(SystemExit):
            self.run_cli()
        self.assertEqual(out.getvalue(), '')

    def test_the_service_pages_an_unnarrowed_listing_for_a_widget(self) -> None:
        self.make_all()
        self.assertEqual(list(self.page(limit=2).ids), [IDS[6], IDS[5]])

if __name__ == '__main__':
    unittest.main()
