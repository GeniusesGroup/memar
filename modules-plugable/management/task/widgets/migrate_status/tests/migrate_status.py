#!/usr/bin/env python3
# For license and copyright information please see the LEGAL file in the code repository
from __future__ import annotations
TIER = 'unit'
BUDGET_SECONDS = 60
import sys
import unittest
from importlib import import_module
from pathlib import Path
from types import SimpleNamespace
from unittest import mock
TESTS = Path(__file__).resolve().parent
TOP = next(p for p in TESTS.parents if (p / 'modules-plugable').is_dir() and (p / 'bundles').is_dir())
sys.path.insert(0, str(TOP / 'bundles' / 'memar' / 'services'))
sys.path.insert(1, str(TOP / 'bundles' / 'memar'))
sys.path.insert(2, str(TOP))
sys.dont_write_bytecode = True
from modules.identity.identifier.spelling import parse
_m_label = import_module('modules.knowledge.label.primitive.label')
_m_volatile = import_module('modules.computer.memory.volatile.volatile')
_m_graph = import_module('modules-plugable.math.graph.graph')
_m_wiring = import_module('modules-plugable.knowledge.label.services.graph-wiring.graph_wiring')
_m_label_ops = import_module('modules-plugable.knowledge.label.services.graph_label_ops')
_allow_label = import_module('modules-plugable.knowledge.label.services.allow-label.allow-label').allow
_m_rank_ops = import_module('modules-plugable.identity.thing.priority.services.graph_priority_ops')
_m_rank = import_module('modules-plugable.identity.thing.priority.primitive.rank')
_m_task_id = import_module('modules-plugable.management.task.services.task_identifier')
_m_things = import_module('modules-plugable.management.task.services.task_thing_services')
_m_cores = import_module('modules-plugable.management.task.tests.plan_cores')
_m_services = import_module('modules.process.service.primitive.registry')
_m_priority = import_module('modules-plugable.identity.thing.priority.labels.Priority')
status_faces = import_module('modules-plugable.knowledge.label.status.services.register_services')
priority_faces = import_module('modules-plugable.identity.thing.priority.services.register_services')
label_faces = import_module('modules-plugable.knowledge.label.services.register_services')
_m_widget = import_module('modules-plugable.management.task.widgets.migrate_status.migrate_status')
_m_errors = import_module('modules-plugable.management.task.widgets.migrate_status.errors.errors')
Labels = _m_label.Labels
Registry = _m_services.Registry
Label_Priority = _m_priority.Label_Priority
Volatile = _m_volatile.Volatile
Graph_Store = _m_graph.Graph_Store
LAYOUT_COMPACT = _m_graph.LAYOUT_COMPACT
GraphWiring = _m_wiring.GraphWiring
labels_on_graph = _m_label_ops.labels_on_graph
priority_on_graph = _m_rank_ops.priority_on_graph
Priority_Rank = _m_rank.Priority_Rank
thing_id_of = _m_task_id.of_folder
status_words = _m_things.status_words
Memory = _m_cores.Memory
migrate = _m_widget.migrate
MigrateStatus_Error_NoProject = _m_errors.MigrateStatus_Error_NoProject
MigrateStatus_Error_Differs = _m_errors.MigrateStatus_Error_Differs
IMPLEMENT = Labels.read('implement(20261017-T131924.467003838Z-98AC0E9E47DC1376)')
DOCS = Labels.read('docs(19730727-T025950.684291072Z-80000000000000D1)')
TITLES = {held.as_label.id: held.as_label.title for held in status_words()}
TITLES[Label_Priority.as_label.id] = Label_Priority.as_label.title
SET_STATUS = _m_widget.SERVICE_SET_STATUS
READ_STATUS = _m_widget.SERVICE_READ_STATUS
SET_PRIORITY = _m_widget.SERVICE_SET_PRIORITY
READ_PRIORITY = _m_widget.SERVICE_READ_PRIORITY
ATTACH_LABEL = _m_widget.SERVICE_ATTACH_LABEL
READ_LABELS = _m_widget.SERVICE_READ_LABELS
CALLED = {SET_STATUS, READ_STATUS, SET_PRIORITY, READ_PRIORITY, ATTACH_LABEL, READ_LABELS}
FORBIDDEN = ('GraphLabelStore', 'GraphRankStore', 'GraphWiring', 'set_status', 'open_label_store', 'open_graph')
for each in (IMPLEMENT, DOCS):
    for label in each:
        TITLES[label.id] = label.title
PROJECT = 'p'
T1 = '20261102-T135935Z-00001'
T2 = '20261102-T135935Z-00002'
T3 = '20261102-T135935Z-00003'
MISSING = '20261102-T135935Z-00004'


class Counting(Volatile):

    def __init__(self) -> None:
        super().__init__()
        self.batches = 0

    def batch(self, expect, write):
        self.batches += 1
        return super().batch(expect, write)


class ManyFacts:

    def __init__(self, **tasks) -> None:
        self.tasks = tasks

    def read_status(self, project, task): return self.tasks[task].read_status(project, task)
    def read_labels(self, project, task): return self.tasks[task].read_labels(project, task)
    def read_priority_rank(self, project, task): return self.tasks[task].read_priority_rank(project, task)

    def written(self) -> list:
        return [key for each in self.tasks.values() for key in each.writes]

    def snapshot(self) -> dict:
        return {name: dict(each.facts) for name, each in self.tasks.items()}


def tasks_of(*ids):
    return lambda project: list(ids)


def three() -> ManyFacts:
    return ManyFacts(**{
        T1: Memory(status='complete', priority_rank=''),
        T2: Memory(status='blocked', labels=Labels((*IMPLEMENT, *DOCS)), priority_rank=''),
        T3: Memory(status='active', priority_rank='8'),
    })


def opened(volatile=None) -> tuple:
    volatile = volatile if volatile is not None else Counting()
    graph = Graph_Store(volatile, LAYOUT_COMPACT)
    for label in (*IMPLEMENT, *DOCS):
        _allow_label(graph, parse(label.id), thing_id_of(T2))
    volatile.batches = 0
    seen = []

    def open_graph(project, needs):
        seen.append(project)
        return graph
    return (GraphWiring(open_graph, TITLES.get), graph, volatile, seen)


class Recording:

    def __init__(self, inner) -> None:
        self.inner = inner
        self.asked = []

    def get_by_id(self, service_identifier):
        self.asked.append(service_identifier)
        return self.inner.get_by_id(service_identifier)


def registry_over(opener) -> Recording:
    services = Registry()
    status_faces.register_services(services, opener=lambda: opener)
    priority_faces.register_services(services, opener=lambda: opener)
    label_faces.register_services(services, lambda: opener)
    return Recording(services)


def run(facts, opener, project=PROJECT, verify=False, dry_run=False, ids=None):
    said = []
    plan = migrate(project, ids or tasks_of(T1, T2, T3), facts, registry_over(opener), verify, dry_run, said.append)
    return (plan, said)


def status_of(opener, project, task):
    graph = opener.open_graph(project)
    held = labels_on_graph(graph, opener.title_of_project(project)).get(thing_id_of(task))
    return sorted(item.title for item in held)


def rank_of(opener, project, task):
    return priority_on_graph(opener.open_graph(project)).get_rank(thing_id_of(task))


class TaskEnumeration(unittest.TestCase):

    def test_migration_enumerates_tasks_without_the_task_ids_label_and_status_reads(self) -> None:
        listing = import_module('modules-plugable.management.task.services.list')
        ids = import_module('modules-plugable.management.task.services.ids')
        with mock.patch.object(listing, 'find_tasks', return_value=(SimpleNamespace(id=T1), SimpleNamespace(id=T2))) as find, mock.patch.object(ids, 'ids_page', return_value=ids.Page((T3,), '')):
            self.assertEqual(_m_widget._task_ids(PROJECT), [T1, T2])
        find.assert_called_once_with(project=PROJECT)


class Migrate(unittest.TestCase):

    def test_status_labels_and_rank_of_three_tasks_land_on_the_thing_ids(self) -> None:
        opener, _, _, _ = opened()
        run(three(), opener)
        self.assertEqual(status_of(opener, PROJECT, T1), ['Complete'])
        self.assertEqual(status_of(opener, PROJECT, T2), sorted(['Blocked', 'docs', 'implement']))
        self.assertEqual(status_of(opener, PROJECT, T3), ['Active', 'Priority'])
        self.assertIsNone(rank_of(opener, PROJECT, T1))
        self.assertEqual(rank_of(opener, PROJECT, T3), Priority_Rank(8))

    def test_a_task_gets_one_status_even_when_the_graph_held_another(self) -> None:
        opener, _, _, _ = opened()
        run(three(), opener)
        changed = ManyFacts(**{T1: Memory(status='active')})
        run(changed, opener, ids=tasks_of(T1))
        self.assertEqual(status_of(opener, PROJECT, T1), ['Active'])

    def test_a_status_word_that_names_no_status_writes_no_status_label(self) -> None:
        opener, _, _, _ = opened()
        run(ManyFacts(**{T1: Memory(status='open')}), opener, ids=tasks_of(T1))
        self.assertEqual(status_of(opener, PROJECT, T1), [])

    def test_the_second_run_writes_nothing(self) -> None:
        opener, _, volatile, _ = opened()
        first, _ = run(three(), opener)
        self.assertGreater(first.written, 0)
        batches = volatile.batches
        second, _ = run(three(), opener)
        self.assertEqual(second.written, 0)
        self.assertEqual(volatile.batches, batches)

    def test_dry_run_writes_nothing_and_says_what_it_would(self) -> None:
        opener, _, volatile, _ = opened()
        plan, said = run(three(), opener, dry_run=True)
        self.assertEqual(volatile.batches, 0)
        self.assertEqual(plan.written, 0)
        self.assertGreater(plan.planned, 0)
        self.assertTrue(any(T3 in line for line in said))

    def test_the_facts_of_the_tasks_are_never_written(self) -> None:
        opener, _, _, _ = opened()
        facts = three()
        before = facts.snapshot()
        run(facts, opener)
        run(facts, opener, verify=True)
        self.assertEqual(facts.written(), [])
        self.assertEqual(facts.snapshot(), before)

    def test_an_absent_project_raises_and_opens_no_graph(self) -> None:
        opener, _, volatile, seen = opened()
        with self.assertRaises(MigrateStatus_Error_NoProject):
            run(three(), opener, project=None)
        self.assertEqual(seen, [])
        self.assertEqual(volatile.batches, 0)

    def test_a_failure_part_way_leaves_the_facts_unchanged(self) -> None:
        opener, _, _, _ = opened()
        facts = three()
        before = facts.snapshot()
        with self.assertRaises(KeyError):
            run(facts, opener, ids=tasks_of(T1, T2, MISSING))
        self.assertEqual(facts.snapshot(), before)
        self.assertEqual(facts.written(), [])


class ServicesOnly(unittest.TestCase):

    def test_it_asks_the_registry_only_for_the_six_services_by_their_identifiers(self) -> None:
        opener, _, _, _ = opened()
        registry = registry_over(opener)
        migrate(PROJECT, tasks_of(T1, T2, T3), three(), registry, False, False, lambda line: None)
        self.assertTrue(registry.asked)
        self.assertLessEqual(set(registry.asked), CALLED)
        self.assertTrue({SET_STATUS, SET_PRIORITY, ATTACH_LABEL} <= set(registry.asked))

    def test_it_reads_back_through_the_read_services_when_it_verifies(self) -> None:
        opener, _, _, _ = opened()
        run(three(), opener)
        registry = registry_over(opener)
        migrate(PROJECT, tasks_of(T1, T2, T3), three(), registry, True, False, lambda line: None)
        self.assertLessEqual(set(registry.asked), {READ_STATUS, READ_PRIORITY, READ_LABELS})
        self.assertTrue({READ_STATUS, READ_PRIORITY, READ_LABELS} <= set(registry.asked))

    def test_it_holds_no_store_and_no_status_function_and_runs_with_them_made_to_raise(self) -> None:
        text = Path(_m_widget.__file__).read_text(encoding='utf-8')
        for name in FORBIDDEN:
            with self.subTest(name=name):
                self.assertNotIn(name, text)
                self.assertFalse(hasattr(_m_widget, name))
        opener, _, _, _ = opened()
        with mock.patch.object(_m_widget, 'GraphLabelStore', side_effect=AssertionError, create=True), mock.patch.object(_m_widget, 'GraphRankStore', side_effect=AssertionError, create=True), mock.patch.object(_m_widget, 'set_status', side_effect=AssertionError, create=True):
            plan, _ = run(three(), opener)
        self.assertGreater(plan.written, 0)

    def test_a_registry_that_lacks_a_service_fails_before_anything_is_written(self) -> None:
        opener, _, volatile, _ = opened()
        with self.assertRaises(SystemExit):
            migrate(PROJECT, tasks_of(T1, T2, T3), three(), Registry(), False, False, lambda line: None)
        self.assertEqual(volatile.batches, 0)

    def test_run_migration_without_a_project_fails_naming_it(self) -> None:
        with self.assertRaises(SystemExit):
            _m_widget.run_migration(None, False, False)


class Verify(unittest.TestCase):

    def test_verify_passes_after_migrate_and_writes_nothing(self) -> None:
        opener, _, volatile, _ = opened()
        run(three(), opener)
        batches = volatile.batches
        plan, said = run(three(), opener, verify=True)
        self.assertEqual(list(plan.differences), [])
        self.assertEqual(volatile.batches, batches)

    def test_verify_before_migrate_reports_every_difference(self) -> None:
        opener, _, _, _ = opened()
        with self.assertRaises(MigrateStatus_Error_Differs) as caught:
            run(three(), opener, verify=True)
        lines = ' '.join(str(each) for each in caught.exception.differences)
        for task in (T1, T2, T3):
            self.assertIn(task, lines)

    def test_verify_reports_a_rank_altered_in_the_graph_and_prints_it(self) -> None:
        opener, graph, _, _ = opened()
        run(three(), opener)
        priority_on_graph(graph).put_rank(thing_id_of(T3), Priority_Rank(2))
        said = []
        with self.assertRaises(MigrateStatus_Error_Differs) as caught:
            migrate(PROJECT, tasks_of(T1, T2, T3), three(), registry_over(opener), True, False, said.append)
        self.assertEqual(len(caught.exception.differences), 1)
        self.assertTrue(any(T3 in line and 'rank' in line for line in said))

    def test_verify_reports_a_status_altered_in_the_graph(self) -> None:
        opener, _, _, _ = opened()
        run(three(), opener)
        labels_on_graph(opener.open_graph(PROJECT), opener.title_of_project(PROJECT)).put(thing_id_of(T1), Labels(()))
        with self.assertRaises(MigrateStatus_Error_Differs) as caught:
            run(three(), opener, verify=True)
        self.assertEqual(len(caught.exception.differences), 1)

    def test_verify_reports_a_label_missing_from_the_graph(self) -> None:
        opener, _, _, _ = opened()
        run(three(), opener)
        facts = three()
        facts.tasks[T3] = Memory(status='active', labels=DOCS, priority_rank='8')
        with self.assertRaises(MigrateStatus_Error_Differs):
            run(facts, opener, verify=True)

    def test_verify_with_an_absent_project_raises(self) -> None:
        opener, _, _, _ = opened()
        with self.assertRaises(MigrateStatus_Error_NoProject):
            run(three(), opener, project=None, verify=True)


if __name__ == '__main__':
    unittest.main()
