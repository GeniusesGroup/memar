#!/usr/bin/env python3
# For license and copyright information please see the LEGAL file in the code repository
from __future__ import annotations
import sys
import unittest
import unittest.mock
from importlib import import_module
from pathlib import Path
from types import SimpleNamespace

TIER = 'unit'
BUDGET_SECONDS = 60
COST = {'subprocesses': 0, 'writes_files': False, 'clock_waits': False}
TOP = next(p for p in Path(__file__).resolve().parents if p.name == 'memar' and p.parent.name == 'bundles').parent.parent
if str(TOP) not in sys.path:
    sys.path.insert(0, str(TOP))
sys.dont_write_bytecode = True
memory = import_module('bundles.memar.services.memory.memory')
IDENTIFIER = bytes.fromhex('019a2000000070008000000000000001')


class Graph:
    def __init__(self, identifier):
        self.identifier = identifier
        self.closed = False

    def GetGraphIdentifier(self):
        return self.identifier

    def close(self):
        self.closed = True


def selection(identifier=None):
    return SimpleNamespace(Get__Graph_Identifier_Selection=lambda: (identifier, identifier is not None))


class GraphOpening(unittest.TestCase):
    def test_explicit_graph_requires_matching_runtime_bindings(self):
        for identifier, bindings in ((IDENTIFIER, None), (None, object())):
            answer = memory.open_graph(Path('.'), object(), identifier, bindings)
            self.assertIs(answer.reason, memory.OpeningRefusal.NOT_BOUND)

    def test_malformed_identifier_is_refused_before_binding(self):
        answer = memory.open_graph(Path('.'), object(), b'bad', object())
        self.assertIs(answer.reason, memory.OpeningRefusal.MALFORMED)

    def test_explicit_graph_is_bound_with_its_runtime(self):
        graph = Graph(IDENTIFIER)
        needs, runtime = object(), object()
        provider = SimpleNamespace(open_graph=unittest.mock.Mock(return_value=graph))
        with unittest.mock.patch.object(memory, '_select_adapter', return_value=provider):
            self.assertIs(memory.open_graph(Path('.'), needs, IDENTIFIER, runtime), graph)
        provider.open_graph.assert_called_once_with(needs, IDENTIFIER, runtime, None)

    def test_legacy_open_uses_the_configured_layout(self):
        provider = SimpleNamespace(open_legacy_graph=unittest.mock.Mock())
        graph_module = SimpleNamespace(layout_of=lambda project: (2, ''))
        with unittest.mock.patch.object(memory, 'import_module', return_value=graph_module), unittest.mock.patch.object(memory, '_select_adapter', return_value=provider):
            memory.open_graph(Path('.'), 'needs')
        provider.open_legacy_graph.assert_called_once_with('needs', 2)

    def test_invocation_requires_a_selection_or_preselected_graph(self):
        runtime = memory._Graph_Invocation_Runtime(lambda identifier: Graph(identifier))
        with self.assertRaises(RuntimeError):
            runtime.AcquireGraph(selection())

    def test_explicit_legacy_binding_serves_only_unselected_calls(self):
        legacy = Graph(None)
        runtime = memory.legacy_graph_invocation_runtime(Path('.'), needs=object())
        with unittest.mock.patch.object(memory, 'open_graph', return_value=legacy) as open_graph:
            self.assertIs(runtime.AcquireGraph(selection()), legacy)
            open_graph.assert_called_once()
            with self.assertRaisesRegex(RuntimeError, 'no core Graph runtime bindings'):
                runtime.AcquireGraph(selection(IDENTIFIER))
        runtime.ReleaseGraph(legacy)
        self.assertTrue(legacy.closed)

    def test_invocation_releases_selected_or_default_graph(self):
        runtime = memory._Graph_Invocation_Runtime(lambda identifier: Graph(identifier), IDENTIFIER)
        graph = runtime.AcquireGraph(selection())
        self.assertEqual(graph.GetGraphIdentifier(), IDENTIFIER)
        self.assertIsNone(runtime.ReleaseGraph(graph))
        self.assertTrue(graph.closed)

    def test_invocation_closes_a_mismatched_graph(self):
        graph = Graph(bytes(16))
        runtime = memory._Graph_Invocation_Runtime(lambda identifier: graph)
        with self.assertRaises(RuntimeError):
            runtime.AcquireGraph(selection(IDENTIFIER))
        self.assertTrue(graph.closed)

    def test_invocation_propagates_provider_refusal(self):
        refusal = memory.OpenRefused(memory.OpeningRefusal.NOT_BOUND, 'no binding')
        runtime = memory._Graph_Invocation_Runtime(lambda identifier: refusal)
        with self.assertRaisesRegex(RuntimeError, 'no binding'):
            runtime.AcquireGraph(selection(IDENTIFIER))


if __name__ == '__main__':
    unittest.main()
