#!/usr/bin/env python3
# For license and copyright information please see the LEGAL file in the code repository
from __future__ import annotations
import sys
import unittest
import unittest.mock
from importlib import import_module
from pathlib import Path
from types import SimpleNamespace

TIER = 'unit'
BUDGET_SECONDS = 60
COST = {'subprocesses': 0, 'writes_files': False, 'clock_waits': False}
TOP = next(p for p in Path(__file__).resolve().parents if p.name == 'memar' and p.parent.name == 'bundles').parent.parent
if str(TOP) not in sys.path:
    sys.path.insert(0, str(TOP))
sys.dont_write_bytecode = True

memory = import_module('bundles.memar.services.memory.memory')
preferences = import_module('modules.computer.software.edges.manifest.services.preferences')


class Binding:
    def __init__(self, authority):
        self.authority = authority
        self.record = object()

    def same_binding(self, other):
        return self.authority == other.authority

    def open_record(self, needs):
        self.needs = needs
        return self.record


class BindingSelection(unittest.TestCase):
    def setUp(self):
        self.bindings = {'records': 'files', 'other': 'filesystem'}
        self.authorities = {'records': 'one', 'other': 'two'}
        self.provider = SimpleNamespace(bind=lambda project, name: Binding(self.authorities[name]))
        for target, attribute, replacement in (
            (preferences, 'memory_preference', lambda project: self.bindings),
            (preferences, 'preferences_path', lambda project: Path('manifest')),
            (memory, 'adapter_module', lambda name: self.provider if name in ('files', 'filesystem') else None),
        ):
            patch = unittest.mock.patch.object(target, attribute, replacement)
            patch.start()
            self.addCleanup(patch.stop)

    def test_record_provider_receives_the_requested_needs(self):
        needs = object()
        bound = Binding('one')
        with unittest.mock.patch.object(self.provider, 'bind', return_value=bound):
            self.assertIs(memory.open(Path('.'), 'records', needs).reason, memory.OpeningRefusal.SHARED_BINDING)
            self.authorities['other'] = 'two'
        self.bindings.pop('other')
        with unittest.mock.patch.object(self.provider, 'bind', return_value=bound):
            self.assertIs(memory.open(Path('.'), 'records', needs), bound.record)
        self.assertIs(bound.needs, needs)

    def test_aliases_cannot_bind_two_classes_to_one_authority(self):
        self.authorities['other'] = 'one'
        refused = memory.open(Path('.'), 'records', object())
        self.assertIs(refused.reason, memory.OpeningRefusal.SHARED_BINDING)
        self.assertIn('other', refused.detail)

    def test_missing_and_invalid_preferences_are_refused(self):
        self.assertIs(memory.open(Path('.'), 'missing', object()).reason, memory.OpeningRefusal.NOT_BOUND)
        self.bindings = None
        self.assertIs(memory.open(Path('.'), 'records', object()).reason, memory.OpeningRefusal.MALFORMED)

    def test_unknown_provider_is_refused(self):
        self.bindings['records'] = 'unknown'
        self.assertIs(memory.open(Path('.'), 'records', object()).reason, memory.OpeningRefusal.MALFORMED)


if __name__ == '__main__':
    unittest.main()
