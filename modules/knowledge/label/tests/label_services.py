#!/usr/bin/env python3
# For license and copyright information please see the LEGAL file in the code repository
from __future__ import annotations
TIER = 'unit'
BUDGET_SECONDS = 60
import sys
import unittest
import uuid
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
_m_graph = import_module('modules-plugable.computer.memory.store.graph.graph')
_m_services = import_module('modules.process.services.services')
attach_service = import_module('modules-plugable.knowledge.label.services.attach-label-service.attach_label_service')
read_service = import_module('modules-plugable.knowledge.label.services.read-labels-service.read_labels_service')
faces = import_module('modules-plugable.knowledge.label.services.register_services')
Volatile = _m_volatile.Volatile
Graph_Store = _m_graph.Graph_Store
LAYOUT_COMPACT = _m_graph.LAYOUT_COMPACT
GraphWiring = import_module('modules-plugable.management.task.services.graph-wiring.graph_wiring').GraphWiring
Process_Services = _m_services.Process_Services
ATTACH = '4b2d85c3-fc90-5183-9a57-6be190163752'
READ = '711433c0-7a70-53d7-b53d-ae14c4e1117e'
THING_TEXT = '01900000-0000-7000-8000-0000000000e1'
THING = uuid.UUID(THING_TEXT).bytes
PROJECT = 'p'
PROBE_ID = '01900000-0000-7000-8000-0000000000f1'
OTHER_ID = '01900000-0000-7000-8000-0000000000f2'


class Label_Probe(DeclaredLabel):
    title = 'Probe'
    id = PROBE_ID
    labels = ()


TITLES = {PROBE_ID: 'Probe', OTHER_ID: 'other'}


class Counting(Volatile):

    def __init__(self) -> None:
        super().__init__()
        self.batches = 0

    def batch(self, expect, write):
        self.batches += 1
        return super().batch(expect, write)


class Fixture(unittest.TestCase):

    def setUp(self) -> None:
        self.volatile = Counting()
        self.graph = Graph_Store(self.volatile, LAYOUT_COMPACT)
        self.opened = []

        def open_graph(project, needs):
            self.opened.append(project)
            return self.graph
        self.opener = GraphWiring(open_graph, TITLES.get)
        self.services = Process_Services()
        faces.register_services(self.services, lambda: self.opener)

    def call(self, service_id, **arguments):
        return self.services.get_by_id(service_id).do(**arguments)

    def held(self) -> list:
        ops = import_module('modules-plugable.knowledge.label.services.graph_label_ops')
        return sorted(item.title for item in ops.labels_on_graph(self.graph, TITLES.get).get(THING))


class Registered(Fixture):

    def test_both_services_are_registered_under_their_uuids(self) -> None:
        self.assertEqual(attach_service.SERVICE_UUID, ATTACH)
        self.assertEqual(read_service.SERVICE_UUID, READ)
        self.assertEqual(self.services.get_by_id(ATTACH).operation_id(), ATTACH)
        self.assertEqual(self.services.get_by_id(READ).operation_id(), READ)

    def test_the_uuids_are_the_uuid5_of_the_folder_paths_under_memar(self) -> None:
        self.assertEqual(ATTACH, str(uuid.uuid5(uuid.NAMESPACE_URL, 'memar://modules-plugable/knowledge/label/services/attach-label-service')))
        self.assertEqual(READ, str(uuid.uuid5(uuid.NAMESPACE_URL, 'memar://modules-plugable/knowledge/label/services/read-labels-service')))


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
