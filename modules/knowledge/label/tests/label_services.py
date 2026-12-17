#!/usr/bin/env python3
# For license and copyright information please see the LEGAL file in the code repository
from __future__ import annotations
from modules.identity.identifier.spelling import parse
TIER = 'unit'
BUDGET_SECONDS = 60
import sys
import unittest
from importlib import import_module
from pathlib import Path
TESTS = Path(__file__).resolve().parent
TOP = next(p for p in TESTS.parents if (p / 'modules-plugable').is_dir() and (p / 'bundles').is_dir())
sys.path.insert(0, str(TOP / 'bundles' / 'memar' / 'services'))
sys.path.insert(1, str(TOP / 'bundles' / 'memar'))
sys.path.insert(2, str(TOP))
sys.dont_write_bytecode = True
from modules.knowledge.label.primitive.declared_label import DeclaredLabel
_m_volatile = import_module('modules.computer.memory.volatile.volatile')
_m_graph = import_module('modules-plugable.math.graph.graph')
_m_services = import_module('modules.process.service.services.register-service.registry')
attach_service = import_module('modules-plugable.knowledge.label.services.attach-label-service.attach_label_service')
read_service = import_module('modules-plugable.knowledge.label.services.read-labels-service.read_labels_service')
faces = import_module('modules-plugable.knowledge.label.services.register_services')
Volatile = _m_volatile.Volatile
LAYOUT_COMPACT = _m_graph.LAYOUT_COMPACT
GraphWiring = import_module('modules-plugable.knowledge.label.services.graph-wiring.graph_wiring').GraphWiring
Registry = _m_services.Registry
ATTACH = attach_service.SERVICE_IDENTIFIER
READ = read_service.SERVICE_IDENTIFIER
THING_TEXT = '19730727-T025950.684291072Z-80000000000000E1'
THING = parse(THING_TEXT)
PROJECT = 'p'
PROBE_ID = '19730727-T025950.684291072Z-80000000000000F1'
OTHER_ID = '19730727-T025950.684291072Z-80000000000000F2'


class Label_Probe(DeclaredLabel):
    title = 'Probe'
    id = PROBE_ID
    labels = ()


TITLES = {PROBE_ID: 'Probe', OTHER_ID: 'other'}


class Counting(Volatile):

    def __init__(self) -> None:
        super().__init__()
        self.batches = 0
        commit = self._memory.commit

        def counted(snapshot, writes):
            self.batches += 1
            return commit(snapshot, writes)
        self._memory.commit = counted


class Fixture(unittest.TestCase):

    def setUp(self) -> None:
        self.volatile = Counting()
        self.graph = self.volatile.open_legacy_graph(LAYOUT_COMPACT)
        self.opened = []
        allow = import_module('modules-plugable.knowledge.label.services.allow-label.allow-label').allow
        for label_id in (PROBE_ID, OTHER_ID):
            allow(self.graph, parse(label_id), THING)
        self.volatile.batches = 0

        def open_graph(project, needs):
            self.opened.append(project)
            return self.graph
        self.opener = GraphWiring(open_graph, TITLES.get)
        self.services = Registry()
        faces.register_services(self.services, lambda: self.opener)

    def call(self, service_id, **arguments):
        return self.services.get_by_id(service_id).Invoke(**arguments)

    def held(self) -> list:
        ops = import_module('modules-plugable.knowledge.label.services.graph_label_ops')
        return sorted(item.title for item in ops.labels_on_graph(self.graph, TITLES.get).get(THING))


class Registered(Fixture):

    def test_both_services_are_registered_under_their_identifiers(self) -> None:
        self.assertEqual(attach_service.SERVICE_IDENTIFIER, ATTACH)
        self.assertEqual(read_service.SERVICE_IDENTIFIER, READ)
        self.assertEqual(self.services.get_by_id(ATTACH).GetServiceIdentifier(), ATTACH)
        self.assertEqual(self.services.get_by_id(READ).GetServiceIdentifier(), READ)

    def test_service_identifiers_carry_the_day_the_service_file_was_committed(self) -> None:
        from modules.identity.identifier.readable import encode_readable
        self.assertTrue(encode_readable(parse(ATTACH)).startswith('20261122-T062807.'))
        self.assertTrue(encode_readable(parse(READ)).startswith('20261122-T062807.'))
        self.assertNotEqual(encode_readable(parse(ATTACH)), encode_readable(parse(READ)))


class Attach(Fixture):

    def test_a_declared_label_named_by_title_is_attached_and_read_back(self) -> None:
        self.call(ATTACH, thing=THING_TEXT, word='probe', project=PROJECT)
        self.assertEqual(self.held(), ['Probe'])
        self.assertEqual(self.call(READ, thing=THING_TEXT, project=PROJECT).strip(), f'Probe({PROBE_ID})')

    def test_a_declared_label_named_by_id_is_attached(self) -> None:
        self.call(ATTACH, thing=THING_TEXT, word=PROBE_ID, project=PROJECT)
        self.assertEqual(self.held(), ['Probe'])

    def test_a_label_written_title_and_id_is_attached(self) -> None:
        self.call(ATTACH, thing=THING_TEXT, word=f'other({OTHER_ID})', project=PROJECT)
        self.assertEqual(self.held(), ['other'])

    def test_the_second_call_writes_nothing(self) -> None:
        self.call(ATTACH, thing=THING_TEXT, word='probe', project=PROJECT)
        batches = self.volatile.batches
        self.call(ATTACH, thing=THING_TEXT, word='probe', project=PROJECT)
        self.assertEqual(self.volatile.batches, batches)
        self.assertEqual(self.held(), ['Probe'])

    def test_a_thing_keeps_the_labels_it_carried(self) -> None:
        self.call(ATTACH, thing=THING_TEXT, word='probe', project=PROJECT)
        self.call(ATTACH, thing=THING_TEXT, word=f'other({OTHER_ID})', project=PROJECT)
        self.assertEqual(self.held(), ['Probe', 'other'])

    def test_a_word_that_names_no_label_is_refused_and_nothing_is_written(self) -> None:
        with self.assertRaises(SystemExit):
            self.call(ATTACH, thing=THING_TEXT, word='no-such-label-anywhere', project=PROJECT)
        self.assertEqual(self.volatile.batches, 0)

    def test_a_missing_word_is_refused(self) -> None:
        with self.assertRaises(SystemExit):
            self.call(ATTACH, thing=THING_TEXT, word=None, project=PROJECT)

    def test_a_thing_without_a_project_fails_naming_project_path(self) -> None:
        with self.assertRaises(SystemExit) as raised:
            self.call(ATTACH, thing=THING_TEXT, word='probe', project=None)
        self.assertIn('--project-path', str(raised.exception.code))
        self.assertEqual(self.opened, [])

    def test_a_task_id_is_refused_and_no_graph_is_opened(self) -> None:
        with self.assertRaises(SystemExit):
            self.call(ATTACH, thing='20261102-T135935Z-00001', word='probe', project=PROJECT)
        self.assertEqual(self.opened, [])


class Read(Fixture):

    def test_a_thing_that_carries_nothing_reads_as_nothing_and_nothing_is_written(self) -> None:
        self.assertEqual(self.call(READ, thing=THING_TEXT, project=PROJECT).strip(), '')
        self.assertEqual(self.volatile.batches, 0)

    def test_a_task_id_is_refused_and_no_graph_is_opened(self) -> None:
        with self.assertRaises(SystemExit):
            self.call(READ, thing='20261102-T135935Z-00001', project=PROJECT)
        self.assertEqual(self.opened, [])


if __name__ == '__main__':
    unittest.main()
