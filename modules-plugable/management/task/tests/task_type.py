#!/usr/bin/env python3
# For license and copyright information please see the LEGAL file in the code repository
from __future__ import annotations
import sys
import unittest
from importlib import import_module
from pathlib import Path
TOP = next(p for p in Path(__file__).resolve().parents if (p / 'modules-plugable').is_dir() and (p / 'bundles').is_dir())
sys.path.insert(0, str(TOP / 'bundles' / 'memar' / 'services'))
sys.path.insert(1, str(TOP / 'bundles' / 'memar'))
sys.path.insert(2, str(TOP))
sys.dont_write_bytecode = True
from modules.identity.identifier.spelling import fresh, parse, text
from modules.knowledge.content.labels.Topic import Label_Topic
Label_Act = import_module('modules-plugable.management.task.labels.acts.Act').Label_Act
_task_type = import_module('modules-plugable.management.task.task_type')
TASK_TYPE_IDENTIFIER = _task_type.TASK_TYPE_IDENTIFIER
classify = _task_type.classify
_graph = import_module('modules-plugable.math.graph.graph')
_volatile = import_module('modules.computer.memory.volatile.volatile')
_type_is = import_module('modules.math.type.labels.type_is').Label_Type_Is
Label_Status = import_module('modules-plugable.knowledge.label.status.labels.Status').Label_Status


class AllowRecorder:
    def __init__(self):
        self.calls = []

    def Invoke(self, **kwargs):
        self.calls.append(kwargs)


class TypeRecorder:
    def __init__(self, graph):
        self.graph = graph
        self.calls = []

    def Invoke(self, request):
        node, type, project = request.GetNode(), request.GetType(), request.GetProject()
        self.calls.append((node, type, project))
        _put = import_module('modules.math.type.services.put-type-is.put_type_is')
        _put.put_type_is(self.graph, parse(node), parse(type))
        return _put.Put_Type_Is_Response(), None


class Services:
    def __init__(self, services):
        self.services = services

    def get_by_id(self, identifier):
        return self.services.get(identifier)


class Wiring:
    def __init__(self, graph):
        self.graph = graph

    def open_graph(self, project):
        return self.graph


class TaskType(unittest.TestCase):
    def test_task_is_typed_and_only_topic_and_status_kinds_are_allowed(self):
        graph = _graph.Graph_Store(_volatile.Volatile(), _graph.LAYOUT_COMPACT)
        identifier = text(fresh())
        allowed = AllowRecorder()
        type_module = import_module('modules.math.type.services.put-type-is.put_type_is')
        type_service = TypeRecorder(graph)
        classify(identifier, Path('/project'), wiring=Wiring(graph), services=Services({
            type_module.SERVICE_IDENTIFIER: type_service,
            import_module('modules-plugable.knowledge.label.services.allow-label.allow-label').SERVICE_IDENTIFIER: allowed,
        }))
        typed = graph.list_sides(_graph.Graph_ListSidesQuery(parse(identifier), parse(_type_is.id)))
        self.assertEqual(tuple(side.To for side in typed), (parse(TASK_TYPE_IDENTIFIER),))
        self.assertEqual(type_service.calls, [(identifier, TASK_TYPE_IDENTIFIER, Path('/project'))])
        self.assertEqual({call['word'] for call in allowed.calls}, {Label_Topic.id, Label_Status.id})
        self.assertNotIn(Label_Act.id, {call['word'] for call in allowed.calls})
        self.assertTrue(all(call['thing'] == TASK_TYPE_IDENTIFIER for call in allowed.calls))


if __name__ == '__main__':
    unittest.main(verbosity=2)
