#!/usr/bin/env python3
# For license and copyright information please see the LEGAL file in the code repository
from __future__ import annotations
import importlib.util
import sys
import unittest
from pathlib import Path
BUDGET_SECONDS = 15
TESTS = Path(__file__).resolve().parent
TOP = next(p for p in TESTS.parents if (p / 'modules-plugable').is_dir() and (p / 'bundles').is_dir())
sys.dont_write_bytecode = True

def _load(path: Path, name: str):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    assert spec.loader is not None
    spec.loader.exec_module(mod)
    return mod

class Listener:

    def __init__(self) -> None:
        self.events = []

    def event_handler(self, event) -> None:
        self.events.append(event)

class Text_Place(unittest.TestCase):
    """Process: Text_Place request/response EventTargets and RemoveText."""

    @classmethod
    def setUpClass(cls) -> None:
        place = _load(TOP / 'modules' / 'mind' / 'language' / 'text' / 'services' / 'place-text' / 'place-text.py', 'place_ut')
        cls.place = place.Text_Place()

    def test_write_dispatches_request_then_response(self) -> None:
        req = Listener()
        res = Listener()
        self.place.get_request_events().add_event_listener(req)
        self.place.get_response_events().add_event_listener(res)
        version = self.place.write_text('n1', 'hello', expect_absent=True)
        self.assertEqual(version, 1)
        self.assertEqual(req.events[0]['face'], 'request')
        self.assertEqual(req.events[0]['verb'], 'write')
        self.assertEqual(res.events[0]['face'], 'response')
        self.assertEqual(res.events[0]['verb'], 'write')
        self.assertTrue(res.events[0]['created'])

    def test_remove_dispatches_response(self) -> None:
        res = Listener()
        self.place.get_response_events().add_event_listener(res)
        self.place.write_text('n2', 'bye', expect_absent=True)
        self.place.remove_text('n2')
        self.assertEqual(res.events[-1]['verb'], 'remove')
        self.assertEqual(res.events[-1]['name'], 'n2')
        text, _version, found = self.place.find_text('n2')
        self.assertFalse(found)
        self.assertEqual(text, '')

if __name__ == '__main__':
    unittest.main(verbosity=2)
