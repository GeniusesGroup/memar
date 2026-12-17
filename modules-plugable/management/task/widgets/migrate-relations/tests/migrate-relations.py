#!/usr/bin/env python3
# For license and copyright information please see the LEGAL file in the code repository
from modules.identity.identifier.spelling import fresh
from modules.identity.identifier.adopt import earlier_name
import sys
import unittest
from importlib import import_module
from pathlib import Path

BUDGET_SECONDS = 20
TOP = next(p for p in Path(__file__).resolve().parents if (p / 'modules-plugable').is_dir() and (p / 'bundles').is_dir())
sys.path.insert(0, str(TOP / 'bundles' / 'memar' / 'services'))
sys.path.insert(1, str(TOP))
graph_module = import_module('modules-plugable.math.graph.graph')
memory_module = import_module('modules.computer.memory.volatile.volatile')
store_module = import_module('modules.math.graph._entries')
relations = import_module('modules.management.task.edges.task.relation')
migration = import_module('modules-plugable.management.task.widgets.migrate-relations.migrate-relations')


class MigrateRelations(unittest.TestCase):
    def test_legacy_graph_snapshot_application_refuses_persistent_store(self):
        class PersistentGraph:
            store = object()
        task, parent = fresh(), fresh()
        with self.assertRaisesRegex(ValueError, 'simulation'):
            migration._apply_snapshot(PersistentGraph(), ((task, (parent,), ()),), b'tip', lambda: b'tip', source_count=1, graph_quiet=lambda: True)

    def test_direct_legacy_compare_refuses_persistent_graph_writes(self):
        backing = memory_module.Volatile().open_legacy_graph(graph_module.LAYOUT_COMPACT)
        class PersistentGraph:
            store = object()
            layout = graph_module.LAYOUT_COMPACT
            def list_sides(self, query):
                return backing.list_sides(query)
            def put_edge(self, edge):
                raise AssertionError('persistent legacy graph must not be written')
        task, parent = fresh(), fresh()
        self.assertIsInstance(migration.compare(PersistentGraph(), task, (parent,), (), True), store_module.Refused)
        self.assertEqual(backing.list_sides(graph_module.Graph_ListSidesQuery(task, relations.PART_OF)), ())

    def test_preparing_records_reports_each_unresolved_name(self):
        records = (('20261127-T071745Z-28656', b'title: Valid\n'),
                   ('T-1', b'title: First old name\n'), ('T-2', b'title: Second old name\n'))
        snapshots, refused = migration._prepare_records(iter(records))
        self.assertEqual(len(snapshots), 1)
        self.assertEqual([task for task, _ in refused], ['T-1', 'T-2'])

    def test_preparing_records_rejects_cycles_when_all_names_resolve(self):
        first, second = '20261127-T071745Z-28656', '20261126-T071745Z-28656'
        records = ((first, f'parent: {second}\n'.encode()), (second, f'parent: {first}\n'.encode()))
        with self.assertRaisesRegex(ValueError, 'part_of'):
            migration._prepare_records(records)

    def test_snapshot_application_requires_stopped_graph_writers(self):
        graph = memory_module.Volatile().open_legacy_graph(graph_module.LAYOUT_COMPACT)
        task, parent = fresh(), fresh()
        with self.assertRaisesRegex(ValueError, 'writers'):
            migration._apply_snapshot(graph, ((task, (parent,), ()),), b'tip', lambda: b'tip', source_count=1, graph_quiet=lambda: False)
        self.assertEqual(graph.list_sides(graph_module.Graph_ListSidesQuery(task, relations.PART_OF)), ())

    def test_snapshot_application_refuses_an_incomplete_source(self):
        graph = memory_module.Volatile().open_legacy_graph(graph_module.LAYOUT_COMPACT)
        task, parent = fresh(), fresh()
        with self.assertRaisesRegex(ValueError, 'incomplete'):
            migration._apply_snapshot(graph, ((task, (parent,), ()),), b'tip', lambda: b'tip', source_count=2, graph_quiet=lambda: True)
        self.assertEqual(graph.list_sides(graph_module.Graph_ListSidesQuery(task, relations.PART_OF)), ())

    def test_snapshot_application_checks_every_task_before_writing(self):
        graph = memory_module.Volatile().open_legacy_graph(graph_module.LAYOUT_COMPACT)
        first, second, parent, unexpected = (fresh() for _ in range(4))
        graph.put_edge(graph_module.Graph_PutEdge(graph.layout, second, relations.PART_OF, unexpected, relations.HAS_PART))
        snapshots = ((first, (parent,), ()), (second, (), ()))
        with self.assertRaisesRegex(ValueError, 'differs'):
            migration._apply_snapshot(graph, snapshots, b'tip', lambda: b'tip', source_count=2, graph_quiet=lambda: True)
        self.assertEqual(graph.list_sides(graph_module.Graph_ListSidesQuery(first, relations.PART_OF)), ())

    def test_snapshot_application_refuses_changed_source_and_can_resume(self):
        graph = memory_module.Volatile().open_legacy_graph(graph_module.LAYOUT_COMPACT)
        task, parent = fresh(), fresh()
        snapshots = ((task, (parent,), ()),)
        with self.assertRaisesRegex(ValueError, 'source changed'):
            migration._apply_snapshot(graph, snapshots, b'first', lambda: b'second', source_count=1, graph_quiet=lambda: True)
        self.assertEqual(graph.list_sides(graph_module.Graph_ListSidesQuery(task, relations.PART_OF)), ())
        self.assertEqual(migration._apply_snapshot(graph, snapshots, b'tip', lambda: b'tip', source_count=1, graph_quiet=lambda: True), 1)
        self.assertEqual(migration._apply_snapshot(graph, snapshots, b'tip', lambda: b'tip', source_count=1, graph_quiet=lambda: True), 0)
        self.assertEqual(len(graph.list_sides(graph_module.Graph_ListSidesQuery(task, relations.PART_OF))), 1)

    def test_source_change_mid_application_stops_and_retry_completes(self):
        graph = memory_module.Volatile().open_legacy_graph(graph_module.LAYOUT_COMPACT)
        first, second, parent = fresh(), fresh(), fresh()
        versions = iter((b'old', b'old', b'old', b'new'))
        snapshots = ((first, (parent,), ()), (second, (parent,), ()))
        with self.assertRaisesRegex(ValueError, 'source changed'):
            migration._apply_snapshot(graph, snapshots, b'old', lambda: next(versions), source_count=2, graph_quiet=lambda: True)
        self.assertEqual(len(graph.list_sides(graph_module.Graph_ListSidesQuery(first, relations.PART_OF))), 1)
        self.assertEqual(graph.list_sides(graph_module.Graph_ListSidesQuery(second, relations.PART_OF)), ())
        self.assertEqual(migration._apply_snapshot(graph, snapshots, b'new', lambda: b'new', source_count=2, graph_quiet=lambda: True), 1)

    def test_graph_writers_restart_mid_application_stops_before_next_write(self):
        graph = memory_module.Volatile().open_legacy_graph(graph_module.LAYOUT_COMPACT)
        first, second, parent = fresh(), fresh(), fresh()
        quiet = iter((True, True, True, False))
        snapshots = ((first, (parent,), ()), (second, (parent,), ()))
        with self.assertRaisesRegex(ValueError, 'writers'):
            migration._apply_snapshot(graph, snapshots, b'tip', lambda: b'tip', source_count=2, graph_quiet=lambda: next(quiet))
        self.assertEqual(len(graph.list_sides(graph_module.Graph_ListSidesQuery(first, relations.PART_OF))), 1)
        self.assertEqual(graph.list_sides(graph_module.Graph_ListSidesQuery(second, relations.PART_OF)), ())

    def test_resolved_legacy_records_migrate_and_verify_in_both_layouts(self):
        first, second, third = ('20261127-T071745Z-28656', '20261126-T071745Z-28656', '20261125-T071745Z-28656')
        records = ((first, f'parent: {second}\ndepends_on: {third}\n'.encode()),
                   (second, b'title: Parent\n'), (third, b'title: Blocker\n'))
        snapshots = tuple(migration.prepare_snapshot(task, data) for task, data in records)
        migration.check_snapshot_cycles(snapshots)
        for layout in (graph_module.LAYOUT_COMPACT, graph_module.LAYOUT_PER_EDGE):
            with self.subTest(layout=layout):
                graph = memory_module.Volatile().open_legacy_graph(layout)
                for task, parents, blockers in snapshots:
                    self.assertIsInstance(migration.compare(graph, task, parents, blockers, True), tuple)
                for task, parents, blockers in snapshots:
                    self.assertEqual(migration.compare(graph, task, parents, blockers, False), ((), (), (), (), (), ()))
                task, parent, blocker = (snapshot[0] for snapshot in snapshots)
                self.assertEqual(tuple(side.To for side in graph.list_sides(graph_module.Graph_ListSidesQuery(parent, relations.HAS_PART))), (task,))
                self.assertEqual(tuple(side.To for side in graph.list_sides(graph_module.Graph_ListSidesQuery(blocker, relations.BLOCKS))), (task,))

    def test_preflight_refuses_cycles_in_each_relation(self):
        first, second = fresh(), fresh()
        with self.assertRaisesRegex(ValueError, 'part_of'):
            migration.check_snapshot_cycles(((first, (second,), ()), (second, (first,), ())))
        with self.assertRaisesRegex(ValueError, 'blocked_by'):
            migration.check_snapshot_cycles(((first, (), (second,)), (second, (), (first,))))

    def test_preflight_accepts_acyclic_relations_to_external_vertices(self):
        first, second, external = fresh(), fresh(), fresh()
        migration.check_snapshot_cycles(((first, (second, external), ()), (second, (), (external,))))

    def test_preflight_refuses_duplicate_task_identities(self):
        task = fresh()
        with self.assertRaisesRegex(ValueError, 'duplicate'):
            migration.check_snapshot_cycles(((task, (), ()), (task, (), ())))

    def test_self_relation_is_refused_without_writing(self):
        graph = memory_module.Volatile().open_legacy_graph(graph_module.LAYOUT_COMPACT)
        task = fresh()
        for parents, blockers in (((task,), ()), ((), (task,))):
            with self.subTest(parents=parents, blockers=blockers):
                self.assertIsInstance(migration.compare(graph, task, parents, blockers, True), store_module.Refused)
        self.assertEqual(graph.list_sides(graph_module.Graph_ListSidesQuery(task, relations.PART_OF)), ())
        self.assertEqual(graph.list_sides(graph_module.Graph_ListSidesQuery(task, relations.BLOCKED_BY)), ())

    def test_iterator_inputs_are_not_consumed_by_validation(self):
        graph = memory_module.Volatile().open_legacy_graph(graph_module.LAYOUT_COMPACT)
        task, parent, blocker = fresh(), fresh(), fresh()
        result = migration.compare(graph, task, iter((parent,)), iter((blocker,)), True)
        self.assertEqual(result, ((parent,), (), (blocker,), (), (), ()))

    def test_legacy_snapshot_resolves_task_parent_and_dependency(self):
        identity = import_module('modules-plugable.management.task.services.task_identifier')
        task = '20261127-T071745Z-28656'
        parent = '20261126-T071745Z-28656'
        blocker = '20261125-T071745Z-28656'
        data = f'title: Task\nparent: {parent}\ndepends_on: {blocker}\n'.encode()
        self.assertEqual(migration.prepare_snapshot(task, data),
                         (identity.of_folder(task), (identity.of_folder(parent),), (identity.of_folder(blocker),)))

    def test_legacy_snapshot_refuses_unsupported_and_cross_project_identities(self):
        with self.assertRaises(ValueError):
            migration.prepare_snapshot('T-1', b'title: Task\n')
        with self.assertRaises(ValueError):
            migration.prepare_snapshot('20261127-T071745Z-28656', b'depends_on: another/20261125-T071745Z-28656\n')

    def test_legacy_snapshot_uses_supplied_identity_owner_for_old_names(self):
        task, parent = fresh(), fresh()
        names = {'T-1': task, 'T-2': parent}
        self.assertEqual(migration.prepare_snapshot('T-1', b'parent: T-2\n', resolve=names.__getitem__),
                         (task, (parent,), ()))

    def test_legacy_snapshot_refuses_incomplete_identity_owner_answer(self):
        with self.assertRaises(ValueError):
            migration.prepare_snapshot('T-1', b'title: Task\n', resolve=lambda _: b'bad')

    def test_legacy_snapshot_refuses_duplicate_relation_keys(self):
        data = b'parent: 20261126-T071745Z-28656\nparent: 20261125-T071745Z-28656\n'
        with self.assertRaises(ValueError):
            migration.prepare_snapshot('20261127-T071745Z-28656', data)

    def test_legacy_snapshot_never_discards_bad_dependency_words(self):
        for data in (b'depends_on: missing, 20261125-T071745Z-28656\n',
                     b'depends_on: 20261125-T071745Z-28656\n  second\n',
                     b'parent:20261125-T071745Z-28656\n',
                     b'parent: \xff\n'):
            with self.subTest(data=data), self.assertRaises(ValueError):
                migration.prepare_snapshot('20261127-T071745Z-28656', data)

    def test_earlier_relation_identity_refuses_migration_without_writing(self):
        base = 'memar://modules-plugable/management/task/relation/'
        for name, reverse in (('parent', 'parent_of'), ('parent_of', 'parent'),
                              ('depends_on', 'depends_for'), ('depends_for', 'depends_on')):
            for layout in (graph_module.LAYOUT_COMPACT, graph_module.LAYOUT_PER_EDGE):
                with self.subTest(name=name, layout=layout):
                    graph = memory_module.Volatile().open_legacy_graph(layout)
                    task, parent = fresh(), fresh()
                    old_part, old_reverse = earlier_name(base + name), earlier_name(base + reverse)
                    graph.put_edge(graph_module.Graph_PutEdge(layout, task, old_part, parent, old_reverse))
                    answer = migration.compare(graph, task, (parent,), (), True)
                    self.assertIsInstance(answer, store_module.Refused)
                    self.assertEqual(graph.list_sides(graph_module.Graph_ListSidesQuery(task, relations.PART_OF)), ())
                    self.assertEqual(len(graph.list_sides(graph_module.Graph_ListSidesQuery(task, old_part))), 1)

    def test_dry_run_apply_and_repeat(self):
        for layout in (graph_module.LAYOUT_COMPACT, graph_module.LAYOUT_PER_EDGE):
            with self.subTest(layout=layout):
                graph = memory_module.Volatile().open_legacy_graph(layout)
                task, parent, blocker = (fresh() for _ in range(3))
                self.assertEqual(migration.compare(graph, task, (parent, parent), (blocker,), False), ((parent,), (), (blocker,), (), (), ()))
                self.assertEqual(graph.list_sides(graph_module.Graph_ListSidesQuery(task, relations.PART_OF)), ())
                self.assertEqual(migration.compare(graph, task, (parent,), (blocker,), True), ((parent,), (), (blocker,), (), (), ()))
                self.assertEqual(migration.compare(graph, task, (parent,), (blocker,), True), ((), (), (), (), (), ()))
                self.assertEqual(tuple(s.To for s in graph.list_sides(graph_module.Graph_ListSidesQuery(parent, relations.HAS_PART))), (task,))
                self.assertEqual(tuple(s.To for s in graph.list_sides(graph_module.Graph_ListSidesQuery(blocker, relations.BLOCKS))), (task,))

    def test_extra_graph_relations_are_reported_without_deletion(self):
        graph = memory_module.Volatile().open_legacy_graph(graph_module.LAYOUT_COMPACT)
        task, parent = fresh(), fresh()
        graph.put_edge(graph_module.Graph_PutEdge(graph.layout, task, relations.PART_OF, parent, relations.HAS_PART))
        self.assertEqual(migration.compare(graph, task, (), (), True), ((), (parent,), (), (), (), ()))
        self.assertEqual(len(graph.list_sides(graph_module.Graph_ListSidesQuery(task, relations.PART_OF))), 1)

    def test_extra_relations_prevent_adding_missing_relations(self):
        graph = memory_module.Volatile().open_legacy_graph(graph_module.LAYOUT_COMPACT)
        task, extra, missing = (fresh() for _ in range(3))
        graph.put_edge(graph_module.Graph_PutEdge(graph.layout, task, relations.PART_OF, extra, relations.HAS_PART))
        self.assertEqual(migration.compare(graph, task, (missing,), (), True), ((missing,), (extra,), (), (), (), ()))
        self.assertEqual(tuple(side.To for side in graph.list_sides(graph_module.Graph_ListSidesQuery(task, relations.PART_OF))), (extra,))

    def test_graph_read_failure_is_returned(self):
        class Failed:
            def list_sides(self, query):
                return store_module.Unavailable(None)
        self.assertIsInstance(migration.compare(Failed(), fresh(), (), (), True), store_module.Unavailable)

    def test_duplicate_graph_edges_are_reported(self):
        graph = memory_module.Volatile().open_legacy_graph(graph_module.LAYOUT_COMPACT)
        task, parent = fresh(), fresh()
        for _ in range(2):
            graph.put_edge(graph_module.Graph_PutEdge(graph.layout, task, relations.PART_OF, parent, relations.HAS_PART))
        self.assertEqual(migration.compare(graph, task, (parent,), (), False), ((), (parent,), (), (), (), ()))

    def test_existing_legacy_direction_is_not_written_twice(self):
        graph = memory_module.Volatile().open_legacy_graph(graph_module.LAYOUT_COMPACT)
        task, blocker = fresh(), fresh()
        graph.put_edge(graph_module.Graph_PutEdge(graph.layout, task, relations.BLOCKED_BY, blocker, relations.BLOCKS))
        self.assertEqual(migration.compare(graph, task, (), (blocker,), True), ((), (), (), (), (), ()))
        self.assertEqual(len(graph.list_sides(graph_module.Graph_ListSidesQuery(blocker, relations.BLOCKS))), 1)

    def test_failed_write_is_returned(self):
        class Failed:
            layout = graph_module.LAYOUT_COMPACT
            store = memory_module.Volatile().open_legacy_graph(graph_module.LAYOUT_COMPACT).store
            def list_sides(self, query):
                return ()
            def put_edge(self, edge):
                return store_module.Unavailable(None)
        self.assertIsInstance(migration.compare(Failed(), fresh(), (fresh(),), (), True), store_module.Unavailable)

    def test_retry_after_partial_write_does_not_duplicate_existing_edge(self):
        graph = memory_module.Volatile().open_legacy_graph(graph_module.LAYOUT_COMPACT)
        task, parent, blocker = (fresh() for _ in range(3))
        class OnceFailed:
            layout = graph.layout
            store = graph.store
            calls = 0
            def list_sides(self, query):
                return graph.list_sides(query)
            def put_edge(self, edge):
                self.calls += 1
                return store_module.Unavailable(None) if self.calls == 2 else graph.put_edge(edge)
        interrupted = OnceFailed()
        self.assertIsInstance(migration.compare(interrupted, task, (parent,), (blocker,), True), store_module.Unavailable)
        self.assertEqual(migration.compare(graph, task, (parent,), (blocker,), True), ((), (), (blocker,), (), (), ()))
        self.assertEqual(migration.compare(graph, task, (parent,), (blocker,), False), ((), (), (), (), (), ()))
        self.assertEqual(len(graph.list_sides(graph_module.Graph_ListSidesQuery(task, relations.PART_OF))), 1)

    def test_asymmetric_graph_prevents_writes(self):
        graph = memory_module.Volatile().open_legacy_graph(graph_module.LAYOUT_COMPACT)
        task, parent, other = (fresh() for _ in range(3))
        graph.put_edge(graph_module.Graph_PutEdge(graph.layout, task, relations.PART_OF, parent, relations.HAS_PART))
        class Asymmetric:
            layout = graph.layout
            def list_sides(self, query):
                return () if query.From == parent and query.Relation == relations.HAS_PART else graph.list_sides(query)
            def put_edge(self, edge):
                raise AssertionError('writes must wait for reconciliation')
        self.assertEqual(migration.compare(Asymmetric(), task, (parent, other), (), True), ((other,), (), (), (), (parent,), ()))


if __name__ == '__main__':
    unittest.main(verbosity=2)
