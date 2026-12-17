#!/usr/bin/env python3
# For license and copyright information please see the LEGAL file in the code repository
from __future__ import annotations
from modules.identity.identifier.spelling import parse
TIER = 'unit'
BUDGET_SECONDS = 60
import sys
import unittest
from unittest.mock import patch
from importlib import import_module
from pathlib import Path
TESTS = Path(__file__).resolve().parent
TOP = next(p for p in TESTS.parents if (p / 'modules-plugable').is_dir() and (p / 'bundles').is_dir())
sys.path.insert(0, str(TOP / 'bundles' / 'memar' / 'services'))
sys.path.insert(1, str(TOP / 'bundles' / 'memar'))
sys.path.insert(2, str(TOP))
sys.dont_write_bytecode = True
_m_volatile = import_module('modules.computer.memory.volatile.volatile')
_m_graph = import_module('modules-plugable.math.graph.graph')
_m_services = import_module('modules.process.service.services.register-service.registry')
faces = import_module('modules-plugable.knowledge.label.status.services.register_services')
SET = import_module('modules-plugable.knowledge.label.status.services.set-status.set_status').SERVICE_SET
READ = import_module('modules-plugable.knowledge.label.status.services.read-status.read_status').SERVICE_READ
Volatile = _m_volatile.Volatile
LAYOUT_COMPACT = _m_graph.LAYOUT_COMPACT
GraphWiring = import_module('modules-plugable.knowledge.label.services.graph-wiring.graph_wiring').GraphWiring
Registry = _m_services.Registry
status_words = import_module('modules-plugable.management.task.services.task_thing_services').status_words
Label_Queued = import_module('modules-plugable.knowledge.label.status.labels.Queued').Label_Queued
Label_Complete = import_module('modules-plugable.knowledge.label.status.labels.Complete').Label_Complete
_label_relation = import_module('modules.knowledge.label.edges.label.relation')
TITLES = {held.as_label.id: held.as_label.title for held in status_words()}
THING_TEXT = '19730727-T025950.684291072Z-80000000000000E1'
THING = parse(THING_TEXT)
PROJECT = 'p'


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

        def open_graph(project, needs):
            self.opened.append(project)
            return self.graph
        self.opener = GraphWiring(open_graph, TITLES.get)
        self.services = Registry()
        faces.register_services(self.services, opener=lambda: self.opener)

    def call(self, service_id, **arguments):
        return self.services.get_by_id(service_id).Invoke(**arguments)

    def held(self) -> list:
        ops = import_module('modules-plugable.knowledge.label.services.graph_label_ops')
        return sorted(item.title for item in ops.labels_on_graph(self.graph, TITLES.get).get(THING))


class GraphThing(Fixture):

    def test_set_then_read_through_the_registry_round_trips_in_the_graph(self) -> None:
        said = self.call(SET, thing=THING_TEXT, word='Complete', project=PROJECT)
        self.assertIn('status complete', said)
        self.assertEqual(self.held(), ['Complete'])
        read = self.call(READ, thing=THING_TEXT, project=PROJECT)
        self.assertIn('status complete', read)

    def test_a_second_set_of_the_same_word_writes_nothing(self) -> None:
        self.call(SET, thing=THING_TEXT, word='Complete', project=PROJECT)
        batches = self.volatile.batches
        self.call(SET, thing=THING_TEXT, word='complete', project=PROJECT)
        self.assertEqual(self.volatile.batches, batches)

    def test_a_new_status_replaces_the_old_one_in_the_graph(self) -> None:
        self.call(SET, thing=THING_TEXT, word='Active', project=PROJECT)
        self.call(SET, thing=THING_TEXT, word='Blocked', project=PROJECT)
        self.assertEqual(self.held(), ['Blocked'])

    def test_only_from_is_rechecked_after_a_concurrent_graph_status_change(self) -> None:
        self.call(SET, thing=THING_TEXT, word='Queued', project=PROJECT)
        reconcile = self.graph.reconcile_sides
        raced = False

        def change_before_reconcile(change, *, participating=None):
            nonlocal raced
            if not raced:
                raced = True
                reconcile(_m_graph.Graph_ReconcileSides(
                    THING,
                    _label_relation.LABEL,
                    _label_relation.LABEL_OF,
                    (parse(Label_Complete.as_label.id),),
                ))
            return reconcile(change, participating=participating)

        with patch.object(self.graph, 'reconcile_sides', side_effect=change_before_reconcile):
            with self.assertRaises(SystemExit):
                self.call(SET, thing=THING_TEXT, word='Active', only_from=('Queued',), project=PROJECT)

        self.assertEqual(self.held(), ['Complete'])

    def test_a_thing_with_no_status_reads_as_none_and_writes_nothing(self) -> None:
        self.assertIn('status (none)', self.call(READ, thing=THING_TEXT, project=PROJECT))
        self.assertEqual(self.volatile.batches, 0)

    def test_a_task_id_is_not_a_thing_id(self) -> None:
        with self.assertRaises(SystemExit) as missing:
            self.call(SET, thing='T', word='Complete', project=PROJECT)
        self.assertIn('Identifier', str(missing.exception.code))
        self.assertEqual(self.opened, [])

    def test_an_identifier_without_a_project_fails_naming_project_path(self) -> None:
        with self.assertRaises(SystemExit) as raised:
            self.call(SET, thing=THING_TEXT, word='Complete', project=None)
        self.assertIn('--project-path', str(raised.exception.code))
        self.assertEqual(self.opened, [])

    def test_a_project_with_no_graph_bound_is_refused_and_nothing_is_written(self) -> None:
        def unbound(project, needs):
            return type('Answer', (), {'reason': type('Reason', (), {'value': 'NotBound'})(), 'detail': 'no graph bound'})()
        self.opener = GraphWiring(unbound, TITLES.get)
        with self.assertRaises(SystemExit) as raised:
            self.call(SET, thing=THING_TEXT, word='Complete', project=PROJECT)
        self.assertIn('no graph bound', str(raised.exception.code))


if __name__ == '__main__':
    unittest.main()
