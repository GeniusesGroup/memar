#!/usr/bin/env python3
# For license and copyright information please see the LEGAL file in the code repository
from __future__ import annotations
import sys
import unittest
import uuid
from importlib import import_module
from pathlib import Path
TOP = next(p for p in Path(__file__).resolve().parents if (p / 'modules-plugable').is_dir() and (p / 'bundles').is_dir())
sys.path.insert(0, str(TOP / 'bundles' / 'memar' / 'services'))
sys.path.insert(1, str(TOP / 'bundles' / 'memar'))
sys.path.insert(2, str(TOP))
sys.dont_write_bytecode = True
from modules.identity.identifier.spelling import fresh, parse, text
_content_type = import_module('modules.knowledge.content.content_type')
CONTENT_TYPE_IDENTIFIER = _content_type.CONTENT_TYPE_IDENTIFIER
classify = _content_type.classify
_graph = import_module('modules-plugable.math.graph.graph')
_volatile = import_module('modules.computer.memory.volatile.volatile')
_type_is = import_module('modules.math.type.labels.type_is').Label_Type_Is


class GraphRuntime:
    def __init__(self, graph):
        self.graph = graph
        self.acquired = []
        self.released = []

    def AcquireGraph(self, selection):
        self.acquired.append(selection.Get__Graph_Identifier_Selection())
        return self.graph

    def ReleaseGraph(self, graph):
        self.released.append(graph)
        return None


class ContentType(unittest.TestCase):
    def test_new_content_is_typed_through_a_scoped_registered_type_service(self):
        graph = _volatile.Volatile().open_legacy_graph(_graph.LAYOUT_COMPACT)
        identifier = text(fresh())
        runtime = GraphRuntime(graph)

        classify(identifier, graph_runtime=runtime)

        typed = graph.list_sides(_graph.Graph_ListSidesQuery(parse(identifier), uuid.UUID(_type_is.id).bytes))
        self.assertEqual(tuple(side.To for side in typed), (parse(CONTENT_TYPE_IDENTIFIER),))
        self.assertEqual(runtime.acquired, [(None, False)])
        self.assertEqual(runtime.released, [graph])


if __name__ == '__main__':
    unittest.main(verbosity=2)
