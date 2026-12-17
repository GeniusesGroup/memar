#!/usr/bin/env python3
# For license and copyright information please see the LEGAL file in the code repository
from importlib import import_module
from pathlib import Path
import sys
import unittest
from unittest import mock

TIER = 'unit'
BUDGET_SECONDS = 20
TOP = next(p for p in Path(__file__).resolve().parents if (p / 'modules-plugable').is_dir() and (p / 'bundles').is_dir())
sys.path.insert(0, str(TOP / 'bundles' / 'memar' / 'services'))
sys.path.insert(1, str(TOP))

ensure = import_module('modules-plugable.management.task.widgets.ensure.ensure')
things = import_module('modules-plugable.management.task.services.task_thing_services')
task_type = import_module('modules-plugable.management.task.task_type')
task_store = import_module('bundles.memar_adaptor.git.services.task_store')
graph_module = import_module('modules-plugable.math.graph.graph')
volatile = import_module('modules.computer.memory.volatile.volatile')
status_services = import_module('modules-plugable.knowledge.label.status.services.register_services')
readable = import_module('modules.identity.identifier.readable')


class EnsureIdentifier(unittest.TestCase):
    def test_invalid_new_identifier_is_refused_before_any_record_is_created(self):
        project = Path('other-project')
        with mock.patch.object(ensure, 'named_project', return_value=project), mock.patch.object(ensure, 'task_dir', side_effect=lambda name: Path(name)), mock.patch.object(task_store, 'tree', return_value={}), mock.patch.object(ensure, 'create_task') as create, mock.patch.object(ensure, 'set_status') as status:
            with self.assertRaises(SystemExit):
                ensure.ensure_task('s-1', title='Invalid identifier', project=str(project))
        create.assert_not_called()
        status.assert_not_called()

    def test_existing_task_is_found_in_the_explicit_project(self):
        project = Path('other-project')
        task = '20261127-T071745Z-28656'
        def tree(name, named_project=None):
            return {'task.yaml': b'title: Already there\n'} if name == task and named_project == project else {}
        with mock.patch.object(ensure, 'named_project', return_value=project), mock.patch.object(ensure, 'task_dir', side_effect=lambda name: Path(name)), mock.patch.object(task_store, 'tree', side_effect=tree), mock.patch.object(ensure, 'create_task') as create, mock.patch.object(ensure, 'reap_once_a_day'):
            self.assertEqual(ensure.ensure_task(task, project=str(project)), (task, Path(task)))
        create.assert_not_called()

    def test_task_in_another_project_is_not_used_as_the_requested_task(self):
        project = Path('other-project')
        task = '20261127-T071745Z-28656'
        def tree(name, named_project=None):
            return {'task.yaml': b'title: Elsewhere\n'} if name == task and named_project is None else {}
        with mock.patch.object(ensure, 'named_project', return_value=project), mock.patch.object(ensure, 'task_dir', side_effect=lambda name: Path(name)), mock.patch.object(task_store, 'tree', side_effect=tree), mock.patch.object(ensure, 'create_task') as create, mock.patch.object(ensure, 'reap_once_a_day'):
            with self.assertRaises(SystemExit):
                ensure.ensure_task(task, project=str(project))
        create.assert_not_called()

    def test_parent_is_resolved_in_the_explicit_project(self):
        project = Path('other-project')
        parent = '20261127-T071745Z-28656'
        def tree(name, named_project=None):
            return {'task.yaml': b'title: Parent\nconversation: parent-conversation\n'} if name == parent and named_project == project else {}
        with mock.patch.object(task_store, 'tree', side_effect=tree):
            self.assertEqual(ensure.linked_conversation('new-task', parent, project), 'parent-conversation')

    def test_queueing_an_existing_task_uses_the_queue_widget(self):
        project = Path('other-project')
        task = '20261127-T071745Z-28656'
        def tree(name, named_project=None):
            return {'task.yaml': b'title: Existing\n'} if name == task and named_project == project else {}
        with mock.patch.object(ensure, 'named_project', return_value=project), mock.patch.object(ensure, 'task_dir', side_effect=lambda name: Path(name)), mock.patch.object(task_store, 'tree', side_effect=tree), mock.patch.object(ensure, 'is_claimed', return_value=False), mock.patch.object(ensure._m_queue, 'queue') as queue, mock.patch.object(ensure, 'reap_once_a_day'):
            ensure.ensure_task(task, queued=True, project=str(project))
        queue.assert_called_once_with(task, project, False, ensure._m_things.read_status_key, ensure.set_status)

    def test_task_labels_are_resolved_by_the_label_owner(self):
        project = Path('other-project')
        task = '20261127-T071745Z-28656'
        held = mock.Mock()
        label = import_module('modules.knowledge.label.primitive.label').Label('docs', 'test-id')
        def tree(name, named_project=None):
            return {'task.yaml': b'title: Existing\n'} if name == task and named_project == project else {}
        with mock.patch.object(ensure, 'named_project', return_value=project), mock.patch.object(ensure, 'task_dir', side_effect=lambda name: Path(name)), mock.patch.object(task_store, 'tree', side_effect=tree), mock.patch.object(ensure._m_plan_registry, 'read', return_value=held), mock.patch.object(ensure._m_resolve_label, 'checked', return_value=label) as resolve, mock.patch.object(ensure, 'attach_label') as attach, mock.patch.object(ensure, 'reap_once_a_day'):
            ensure.ensure_task(task, labels=['Topic=docs'], project=str(project))
        resolve.assert_called_once_with(held.registry, 'Topic=docs', ensure.label_distance, held.declarations, project)
        attach.assert_called_once_with(task, label, project)

    def test_new_identifier_is_used_to_write_and_read_status(self):
        graph = volatile.Volatile().open_legacy_graph(graph_module.LAYOUT_COMPACT)
        titles = {member.id: member.title for member in things.status_words()}
        class Wiring:
            def open_graph(self, project):
                return graph
            def title_of_project(self, project):
                return titles.get
        wiring = Wiring()
        services = {
            things.SERVICE_SET_STATUS: status_services.Set_Status(lambda: wiring),
            things.SERVICE_READ_STATUS: status_services.Read_Status(lambda: wiring),
        }
        class Registry:
            def get_by_id(self, identifier):
                return services[identifier]
        created = set()
        def create(path, task, title, parent, conversation, project, depends):
            created.add(str(task))
        def tree(task, project):
            return {'task.yaml': b'title: test\n'} if str(task) in created else {}
        project = Path('project')
        with mock.patch.object(ensure, 'named_project', return_value=project), mock.patch.object(ensure, 'task_dir', side_effect=lambda task: Path(str(task))), mock.patch.object(ensure, 'has_plan', return_value=False), mock.patch.object(ensure, 'create_task', side_effect=create), mock.patch.object(ensure, 'record'), mock.patch.object(ensure, 'reap_once_a_day'), mock.patch.object(task_store, 'tree', side_effect=tree), mock.patch.object(things, 'project_for', return_value=project), mock.patch.object(things, 'registry', return_value=Registry()), mock.patch.object(task_type, 'classify'):
            task, _ = ensure.ensure_task(title='A task', project='project')
            self.assertEqual(things.read_status_key(task, project), 'active')
        self.assertEqual(readable.encode_readable(readable.decode_readable(str(task))), task)


if __name__ == '__main__':
    unittest.main(verbosity=2)
