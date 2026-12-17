#!/usr/bin/env python3
# For license and copyright information please see the LEGAL file in the code repository
from __future__ import annotations

import sys
import unittest
from importlib import import_module
from pathlib import Path

TIER = 'unit'
BUDGET_SECONDS = 30
TOP = next(path for path in Path(__file__).resolve().parents
           if (path / 'modules-plugable').is_dir() and (path / 'bundles').is_dir())
sys.path.insert(0, str(TOP))
sys.dont_write_bytecode = True
view = import_module('modules-plugable.computer.memory.view.view')


class Record_Value_Example:
    def __init__(self, value):
        self.value = value


class Record_Example:
    def __init__(self, identifier, value):
        self.identifier = identifier
        self.value = value

    def GetRecordIdentifier(self):
        return self.identifier

    def GetRecordValue(self):
        return self.value


class Projection(unittest.TestCase):
    def test_presentation_receives_the_complete_record(self):
        value = Record_Value_Example(object())
        record = Record_Example(bytes(16), value)
        received = []

        def show(held):
            received.append((held.GetRecordIdentifier(), held.GetRecordValue()))
            return view.View_Listing((view.View_Entry('notes/second', b'two'),
                                      view.View_Entry('notes/first', b'one')))

        listing = view.View_Presentation(show).Show(record)
        self.assertEqual(received, [(record.GetRecordIdentifier(), value)])
        self.assertEqual(listing.GetCount(), 2)
        self.assertEqual([listing.GetEntry(i).GetURIPath() for i in range(2)],
                         ['notes/second', 'notes/first'])
        entry = listing.GetEntry(0)
        first, second = entry.GetContent(), entry.GetContent()
        self.assertEqual(first, b'two')
        self.assertEqual(second, first)
        self.assertIsNot(first, second)

    def test_duplicate_paths_are_refused(self):
        with self.assertRaises(ValueError):
            view.View_Listing((view.View_Entry('a', b'one'), view.View_Entry('a', b'two')))

    def test_paths_must_be_relative(self):
        for path in ('', '/absolute', '../outside', 'a/../b', 'https://example.test/a', 'a?query', 'a#fragment', r'a\b'):
            with self.subTest(path=path):
                with self.assertRaises(ValueError):
                    view.View_Entry(path, b'content')

    def test_incomplete_record_and_invalid_listing_are_refused(self):
        with self.assertRaises(TypeError):
            view.View_Presentation(lambda record: view.View_Listing()).Show(object())
        with self.assertRaises(TypeError):
            view.View_Presentation(lambda record: {}).Show(Record_Example(bytes(16), object()))
        with self.assertRaises(TypeError):
            view.View_Entry('a', 'text')

    def test_empty_listing_and_bounds(self):
        listing = view.View_Listing()
        self.assertEqual(listing.GetCount(), 0)
        with self.assertRaises(IndexError):
            listing.GetEntry(0)
        with self.assertRaises(IndexError):
            listing.GetEntry(-1)


if __name__ == '__main__':
    unittest.main()
