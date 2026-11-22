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
_m_label_ops = import_module('modules-plugable.knowledge.label.services.graph_label_ops')
GraphWiring = import_module('modules-plugable.management.task.services.graph-wiring.graph_wiring').GraphWiring
_m_services = import_module('modules.process.services.services')
detach_service = import_module('modules-plugable.knowledge.label.services.detach-label-service.detach_label_service')
faces = import_module('modules-plugable.knowledge.label.services.register_services')
composition = import_module('modules.process.services.composition')
Volatile = _m_volatile.Volatile
Graph_Store = _m_graph.Graph_Store
Graph_PutEdge = _m_graph.Graph_PutEdge
Graph_ListSidesQuery = _m_graph.Graph_ListSidesQuery
LAYOUT_COMPACT = _m_graph.LAYOUT_COMPACT
Process_Services = _m_services.Process_Services
ATTACH = '4b2d85c3-fc90-5183-9a57-6be190163752'
READ = '711433c0-7a70-53d7-b53d-ae14c4e1117e'
DETACH = 'cd44554e-901e-500d-ab3c-3cfaf91828d7'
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

    def sides(self) -> tuple:
        return tuple(self.graph.list_sides(Graph_ListSidesQuery(THING, _m_label_ops.LABEL)))

    def copies(self, label_id: str) -> int:
        target = uuid.UUID(label_id).bytes
        return sum(1 for side in self.sides() if side.To == target)

    def seed_copy(self, label_id: str) -> None:
        held = self.sides()
        token = held[0].Token if held else b''
        self.graph.put_edge(Graph_PutEdge(self.graph.layout, THING, _m_label_ops.LABEL, uuid.UUID(label_id).bytes, _m_label_ops.LABEL_OF, b'', token))

    def read_lines(self) -> list:
        return [line for line in self.call(READ, thing=THING_TEXT, project=PROJECT).splitlines() if line.strip()]


class Registered(Fixture):

    def test_the_service_is_registered_under_its_uuid(self) -> None:
        self.assertEqual(detach_service.SERVICE_UUID, DETACH)
        self.assertEqual(self.services.get_by_id(DETACH).operation_id(), DETACH)

    def test_the_uuid_is_the_uuid5_of_the_folder_path_under_memar(self) -> None:
        self.assertEqual(DETACH, str(uuid.uuid5(uuid.NAMESPACE_URL, 'memar://modules-plugable/knowledge/label/services/detach-label-service')))

    def test_the_default_composition_registers_it(self) -> None:
        services = Process_Services()
        composition.register_defaults(services)
        self.assertEqual(services.get_by_id(DETACH).operation_id(), DETACH)


class Detach(Fixture):

    def test_a_held_label_is_removed_and_the_others_stay(self) -> None:
        self.call(ATTACH, thing=THING_TEXT, word='probe', project=PROJECT)
        self.call(ATTACH, thing=THING_TEXT, word=f'other({OTHER_ID})', project=PROJECT)
        self.call(DETACH, thing=THING_TEXT, word='probe', project=PROJECT)
        self.assertEqual(self.read_lines(), [f'other({OTHER_ID})'])

    def test_every_duplicate_copy_is_removed(self) -> None:
        self.call(ATTACH, thing=THING_TEXT, word='probe', project=PROJECT)
        self.call(ATTACH, thing=THING_TEXT, word=f'other({OTHER_ID})', project=PROJECT)
        self.seed_copy(PROBE_ID)
        self.assertEqual(self.copies(PROBE_ID), 2)
        self.call(DETACH, thing=THING_TEXT, word='probe', project=PROJECT)
        self.assertEqual(self.copies(PROBE_ID), 0)
        self.assertEqual(self.read_lines(), [f'other({OTHER_ID})'])

    def test_a_label_not_held_writes_nothing(self) -> None:
        self.call(ATTACH, thing=THING_TEXT, word=f'other({OTHER_ID})', project=PROJECT)
        batches = self.volatile.batches
        self.call(DETACH, thing=THING_TEXT, word='probe', project=PROJECT)
        self.assertEqual(self.volatile.batches, batches)
        self.assertEqual(self.read_lines(), [f'other({OTHER_ID})'])

    def test_a_second_call_writes_nothing(self) -> None:
        self.call(ATTACH, thing=THING_TEXT, word='probe', project=PROJECT)
        self.call(DETACH, thing=THING_TEXT, word='probe', project=PROJECT)
        batches = self.volatile.batches
        self.call(DETACH, thing=THING_TEXT, word='probe', project=PROJECT)
        self.assertEqual(self.volatile.batches, batches)

    def test_a_task_id_is_refused_and_no_graph_is_opened(self) -> None:
        with self.assertRaises(SystemExit):
            self.call(DETACH, thing='20261102-T135935Z-00001', word='probe', project=PROJECT)
        self.assertEqual(self.opened, [])

    def test_a_missing_word_is_refused(self) -> None:
        with self.assertRaises(SystemExit):
            self.call(DETACH, thing=THING_TEXT, word=None, project=PROJECT)

    def test_a_word_that_names_no_label_is_refused_and_nothing_is_written(self) -> None:
        with self.assertRaises(SystemExit):
            self.call(DETACH, thing=THING_TEXT, word='no-such-label-anywhere', project=PROJECT)
        self.assertEqual(self.volatile.batches, 0)


class AttachOnDuplicates(Fixture):

    def test_attach_on_a_held_label_writes_nothing(self) -> None:
        self.call(ATTACH, thing=THING_TEXT, word='probe', project=PROJECT)
        batches = self.volatile.batches
        self.call(ATTACH, thing=THING_TEXT, word='probe', project=PROJECT)
        self.assertEqual(self.volatile.batches, batches)
        self.assertEqual(self.copies(PROBE_ID), 1)

    def test_attach_on_a_label_held_twice_writes_nothing(self) -> None:
        self.call(ATTACH, thing=THING_TEXT, word='probe', project=PROJECT)
        self.seed_copy(PROBE_ID)
        batches = self.volatile.batches
        self.call(ATTACH, thing=THING_TEXT, word='probe', project=PROJECT)
        self.assertEqual(self.volatile.batches, batches)
        self.assertEqual(self.copies(PROBE_ID), 2)

    def test_a_thing_holding_a_label_twice_reads_it_once(self) -> None:
        self.call(ATTACH, thing=THING_TEXT, word='probe', project=PROJECT)
        self.seed_copy(PROBE_ID)
        self.assertEqual(self.read_lines(), [f'Probe({PROBE_ID})'])


if __name__ == '__main__':
    unittest.main()
