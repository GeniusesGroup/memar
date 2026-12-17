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
_m_label_ops = import_module('modules-plugable.knowledge.label.services.graph_label_ops')
GraphWiring = import_module('modules-plugable.knowledge.label.services.graph-wiring.graph_wiring').GraphWiring
_m_services = import_module('modules.process.service.services.register-service.registry')
detach_service = import_module('modules-plugable.knowledge.label.services.detach-label-service.detach_label_service')
faces = import_module('modules-plugable.knowledge.label.services.register_services')
composition = import_module('modules.process.service.services.register-service.composition')
Volatile = _m_volatile.Volatile
Graph_PutEdge = _m_graph.Graph_PutEdge
Graph_ListSidesQuery = _m_graph.Graph_ListSidesQuery
LAYOUT_COMPACT = _m_graph.LAYOUT_COMPACT
Registry = _m_services.Registry
ATTACH = import_module('modules-plugable.knowledge.label.services.attach-label-service.attach_label_service').SERVICE_IDENTIFIER
READ = import_module('modules-plugable.knowledge.label.services.read-labels-service.read_labels_service').SERVICE_IDENTIFIER
DETACH = detach_service.SERVICE_IDENTIFIER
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

    def sides(self) -> tuple:
        return tuple(self.graph.list_sides(Graph_ListSidesQuery(THING, _m_label_ops.LABEL)))

    def copies(self, label_id: str) -> int:
        target = parse(label_id)
        return sum(1 for side in self.sides() if side.To == target)

    def seed_copy(self, label_id: str) -> None:
        held = self.sides()
        token = held[0].Token if held else b''
        self.graph.put_edge(Graph_PutEdge(self.graph.layout, THING, _m_label_ops.LABEL, parse(label_id), _m_label_ops.LABEL_OF, b'', token))

    def read_lines(self) -> list:
        return [line for line in self.call(READ, thing=THING_TEXT, project=PROJECT).splitlines() if line.strip()]


class Registered(Fixture):

    def test_the_service_is_registered_under_its_identifier(self) -> None:
        self.assertEqual(detach_service.SERVICE_IDENTIFIER, DETACH)
        self.assertEqual(self.services.get_by_id(DETACH).GetServiceIdentifier(), DETACH)

    def test_the_identifier_carries_the_day_the_service_file_was_committed(self) -> None:
        from modules.identity.identifier.readable import encode_readable
        self.assertTrue(encode_readable(parse(DETACH)).startswith('20261122-T062807.'))

    def test_the_default_composition_registers_it(self) -> None:
        services = Registry()
        composition.register_defaults(services)
        self.assertEqual(services.get_by_id(DETACH).GetServiceIdentifier(), DETACH)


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
