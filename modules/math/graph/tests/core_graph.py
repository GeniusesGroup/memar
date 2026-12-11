#!/usr/bin/env python3
# For license and copyright information please see the LEGAL file in the code repository
from __future__ import annotations
TIER = 'unit'
BUDGET_SECONDS = 60
import json
import base64
import sys
import unittest
from importlib import import_module
from pathlib import Path
TESTS = Path(__file__).resolve().parent
TOP = next(p for p in TESTS.parents if p.name == 'memar')
if str(TOP) not in sys.path:
    sys.path.insert(0, str(TOP))
_volatile = import_module('modules.computer.memory.volatile.volatile')
_store_catalog = import_module('modules.computer.memory.store.catalog')
_graph = import_module('modules.math.graph.graph')
_store = import_module('modules.computer.memory.store.protocol.store')

class Type_Value:

    def __init__(self, identifier: bytes, parent_type_identifier: bytes | None = None) -> None:
        self.identifier = identifier
        self.parent_type_identifier = parent_type_identifier

    def GetTypeIdentifier(self) -> bytes:
        return self.identifier

class Variable_Value:

    def __init__(self, type_identifier: bytes, value: str) -> None:
        self.type_identifier = type_identifier
        self.value = value
    def GetTypeIdentifier(self) -> bytes:
        return self.type_identifier

class Variable_Field:

    def __init__(self, type_identifier: bytes, parent_type_identifier: bytes, value: Variable_Value) -> None:
        self.type_identifier = type_identifier
        self.parent_type_identifier = parent_type_identifier
        self.value = value

    def GetTypeIdentifier(self) -> bytes:
        return self.type_identifier

    def Get__ParentTypeIdentifier(self) -> bytes:
        return self.parent_type_identifier

    def Get(self) -> Variable_Value:
        return self.value

class String_Codec:

    def __init__(self, encoding: str) -> None:
        self.encoding = encoding

    def encode(self, value: Variable_Value) -> bytes:
        return value.value.encode(self.encoding)

    def decode(self, value: Variable_Value, encoded: bytes) -> None:
        value.value = encoded.decode(self.encoding)

class Fields_Collection:

    def __init__(self, values) -> None:
        self.values = tuple(values)

    def __iter__(self):
        return iter(self.values)

class Runtime_Bindings:

    def __init__(self, *types: Type_Value) -> None:
        self.types = {each.identifier: each for each in types}
        value_type_ids = (identifier for identifier, type_ in self.types.items() if type_.parent_type_identifier is None)
        self.formats = {identifier: 'utf-8' for identifier in value_type_ids}
        self.codecs = {
            (identifier, format_name): String_Codec(format_name)
            for identifier in self.formats
            for format_name in ('utf-8', 'utf-16-le')
        }
        self.new_field_calls = 0
        self.last_write_field = None
        self.refuse_next_encode = False

    def resolve_type(self, identifier: bytes):
        return self.types[identifier]

    def new_field(self, variable_type: Type_Value) -> Variable_Field:
        if self.types.get(variable_type.identifier) is not variable_type or variable_type.parent_type_identifier is None:
            raise TypeError('NewField requires a canonical Variable Type definition')
        parent = self.types[variable_type.parent_type_identifier]
        if self.types.get(parent.identifier) is not parent:
            raise TypeError('NewField requires a canonical parent Type definition')
        self.new_field_calls += 1
        return Variable_Field(variable_type.identifier, parent.identifier, Variable_Value(parent.identifier, ''))

    def get_write_codec(self, field: Variable_Field):
        self.last_write_field = field
        if self.refuse_next_encode:
            self.refuse_next_encode = False
            raise ValueError('Codec refused the Field value')
        parent_type = field.Get__ParentTypeIdentifier()
        format_name = self.formats[parent_type]
        return format_name, self.codecs[(parent_type, format_name)]

    def get_read_codec(self, field: Variable_Field, format_name: str):
        parent_type = field.Get__ParentTypeIdentifier()
        if format_name not in ('utf-8', 'utf-16-le') or parent_type not in self.formats:
            raise ValueError('No Codec is bound for the stored format')
        return self.codecs[(parent_type, format_name)]

def graph_fixture(*, graph_identifier: bytes=b'g' * 16, raw=None, type_values=None):
    raw = raw or _volatile.Volatile()
    store = _store_catalog.Store_Catalog(raw)
    types = type_values or (
        Type_Value(b't' * 16),
        Type_Value(b'u' * 16),
        Type_Value(b'f' * 16, b'v' * 16),
        Type_Value(b'v' * 16),
    )
    runtime = Runtime_Bindings(*types)
    return _graph.Graph_Store(store, graph_identifier, runtime), raw, types, runtime

class CoreGraph(unittest.TestCase):

    def setUp(self) -> None:
        self.graph, self.raw, self.types, self.runtime = graph_fixture()
        self.node_type, self.edge_type, self.field_type, self.value_type = self.types
        self.source = _graph.Graph_Node(self.node_type, b'n' * 16)
        self.target = _graph.Graph_Node(self.node_type, b'm' * 16)
        self.edge = _graph.Graph_Edge(self.edge_type, b'e' * 16, ())

    def test_graph_identity_and_nodes_and_edges_survive_reopen(self) -> None:
        value = Variable_Value(self.value_type.identifier, 'persisted')
        field = Variable_Field(self.field_type.identifier, self.value_type.identifier, value)
        self.runtime.formats[self.value_type.identifier] = 'utf-16-le'
        fields = Fields_Collection((field,))
        edge = _graph.Graph_Edge(self.edge_type, b'e' * 16, fields)
        self.assertIsNone(self.graph.AddNode(self.source))
        self.assertIsNone(self.graph.AddNode(self.target))
        self.assertIsNone(self.graph.AddEdge(_graph.Graph_Slice(self.source, edge, self.target)))
        reopened_runtime = Runtime_Bindings(*self.types)
        reopened = _graph.Graph_Store(_store_catalog.Store_Catalog(self.raw.open()),
                                      self.graph.GetGraphIdentifier(), reopened_runtime)
        self.assertEqual(reopened.GetGraphIdentifier(), self.graph.GetGraphIdentifier())
        slice_, error = reopened.GetSliceForEdge(b'e' * 16)
        self.assertIsNone(error)
        self.assertEqual(slice_.GetEdge().GetTypeIdentifier(), self.edge_type.identifier)
        self.assertEqual(slice_.GetSourceNode().GetNodeIdentifier(), b'n' * 16)
        restored = tuple(slice_.GetEdge().GetFields())
        self.assertEqual(len(restored), 1)
        self.assertEqual(restored[0].GetTypeIdentifier(), self.field_type.identifier)
        self.assertEqual(restored[0].Get__ParentTypeIdentifier(), self.value_type.identifier)
        self.assertEqual(restored[0].Get().GetTypeIdentifier(), self.value_type.identifier)
        self.assertIsNot(restored[0], field)
        self.assertIsNot(restored[0].Get(), value)
        self.assertEqual(restored[0].Get().value, 'persisted')
        edge_payload = json.loads(self.graph._get(self.graph._edge_key(b'e' * 16)))
        encoded_fields = json.loads(bytes.fromhex(edge_payload['fields']))
        self.assertEqual(set(encoded_fields[0]), {'variable_type_identifier', 'format', 'encoded'})
        self.assertEqual(encoded_fields[0]['format'], 'utf-16-le')
        self.assertEqual(base64.b64decode(encoded_fields[0]['encoded']), 'persisted'.encode('utf-16-le'))
        self.assertIs(self.runtime.last_write_field, field)
        self.assertEqual(reopened_runtime.new_field_calls, 1)

    def test_decoded_field_values_are_isolated(self) -> None:
        first = Variable_Field(self.field_type.identifier, self.value_type.identifier,
                               Variable_Value(self.value_type.identifier, 'first'))
        second = Variable_Field(self.field_type.identifier, self.value_type.identifier,
                                Variable_Value(self.value_type.identifier, 'second'))
        edge = _graph.Graph_Edge(self.edge_type, b'i' * 16, Fields_Collection((first, second)))
        self.assertIsNone(self.graph.AddNode(self.source))
        self.assertIsNone(self.graph.AddNode(self.target))
        self.assertIsNone(self.graph.AddEdge(_graph.Graph_Slice(self.source, edge, self.target)))

        reopened_runtime = Runtime_Bindings(*self.types)
        reopened = _graph.Graph_Store(_store_catalog.Store_Catalog(self.raw.open()),
                                      self.graph.GetGraphIdentifier(), reopened_runtime)
        restored_slice, error = reopened.GetSliceForEdge(b'i' * 16)
        self.assertIsNone(error)
        restored = tuple(restored_slice.GetEdge().GetFields())
        self.assertEqual([field.Get().value for field in restored], ['first', 'second'])
        self.assertIsNot(restored[0].Get(), restored[1].Get())

        restored[0].Get().value = 'changed'
        self.assertEqual(restored[1].Get().value, 'second')

    def test_edge_incidence_blocks_node_removal_until_edge_is_removed(self) -> None:
        self.assertIsNone(self.graph.AddNode(self.source))
        self.assertIsNone(self.graph.AddNode(self.target))
        self.assertIsNone(self.graph.AddEdge(_graph.Graph_Slice(self.source, self.edge, self.target)))
        self.assertEqual(self.graph.RemoveNode(b'n' * 16).code, 'NodeHasIncidentEdges')
        self.assertIsNone(self.graph.RemoveEdge(b'e' * 16))
        self.assertIsNone(self.graph.RemoveNode(b'n' * 16))
        self.assertIsNone(self.graph.RemoveNode(b'm' * 16))

    def test_node_removal_detects_an_edge_added_during_incidence_check(self) -> None:
        self.assertIsNone(self.graph.AddNode(self.source))
        self.assertIsNone(self.graph.AddNode(self.target))
        original_list = self.graph._store.list
        changed = False

        def add_edge_after_list(*args, **kwargs):
            nonlocal changed
            result = original_list(*args, **kwargs)
            if not changed:
                changed = True
                edge = _graph.Graph_Edge(self.edge_type, b'x' * 16, ())
                self.assertIsNone(self.graph.AddEdge(_graph.Graph_Slice(self.source, edge, self.target)))
            return result

        self.graph._store.list = add_edge_after_list
        error = self.graph.RemoveNode(b'n' * 16)
        self.assertEqual(error.code, 'GraphChanged')
        self.assertTrue(self.graph.GetGraphNodes().ContainsNode(b'n' * 16))
        self.assertTrue(self.graph.GetGraphEdges().ContainsEdge(b'x' * 16))

    def test_adjacency_and_neighbors_include_a_loop_once(self) -> None:
        self.assertIsNone(self.graph.AddNode(self.source))
        self.assertIsNone(self.graph.AddNode(self.target))
        self.assertIsNone(self.graph.AddEdge(_graph.Graph_Slice(self.source, self.edge, self.target)))
        loop = _graph.Graph_Edge(self.edge_type, b'l' * 16, ())
        self.assertIsNone(self.graph.AddEdge(_graph.Graph_Slice(self.source, loop, self.source)))
        adjacent, error = self.graph.Adjacent(b'n' * 16, b'm' * 16)
        self.assertTrue(adjacent)
        self.assertIsNone(error)
        nodes, error = self.graph.OutgoingNeighbors(b'n' * 16)
        self.assertIsNone(error)
        self.assertTrue(nodes.ContainsNode(b'n' * 16))
        self.assertTrue(nodes.ContainsNode(b'm' * 16))

    def test_edge_fields_are_replaced_as_a_collection(self) -> None:
        self.assertIsNone(self.graph.AddNode(self.source))
        self.assertIsNone(self.graph.AddNode(self.target))
        self.assertIsNone(self.graph.AddEdge(_graph.Graph_Slice(self.source, self.edge, self.target)))
        first = Variable_Field(self.field_type.identifier, self.value_type.identifier, Variable_Value(self.value_type.identifier, 'one'))
        replacement = Variable_Field(self.field_type.identifier, self.value_type.identifier, Variable_Value(self.value_type.identifier, 'two'))
        self.assertIsNone(self.graph.SetEdgeFields(b'e' * 16, (first, replacement)))
        slice_, error = self.graph.GetSliceForEdge(b'e' * 16)
        self.assertIsNone(error)
        self.assertEqual([field.Get().value for field in slice_.GetEdge().GetFields()], ['one', 'two'])
        self.assertIsNone(self.graph.SetEdgeFields(b'e' * 16, ()))
        slice_, error = self.graph.GetSliceForEdge(b'e' * 16)
        self.assertIsNone(error)
        self.assertEqual(tuple(slice_.GetEdge().GetFields()), ())

    def test_codec_refusal_leaves_graph_without_partial_edge(self) -> None:
        self.assertIsNone(self.graph.AddNode(self.source))
        self.assertIsNone(self.graph.AddNode(self.target))
        value = Variable_Field(self.field_type.identifier, self.value_type.identifier, Variable_Value(self.value_type.identifier, 'cannot store'))
        self.runtime.refuse_next_encode = True
        error = self.graph.AddEdge(_graph.Graph_Slice(
            self.source,
            _graph.Graph_Edge(self.edge_type, b'r' * 16, Fields_Collection((value,))),
            self.target,
        ))
        self.assertEqual(error.code, 'FieldsInvalid')
        self.assertFalse(self.graph.GetGraphEdges().ContainsEdge(b'r' * 16))

    def test_node_and_edge_reads_return_store_errors_through_error_channels(self) -> None:
        self.graph._store.get = lambda addresses: _store.Unavailable(_store.Unavailability.FAILED)
        node, node_error = self.graph.GetGraphNodes().GetNode(b'n' * 16)
        edge, edge_error = self.graph.GetGraphEdges().GetEdge(b'e' * 16)
        self.assertIsNone(node)
        self.assertEqual(node_error.code, 'StoreUnavailable')
        self.assertIsNone(edge)
        self.assertEqual(edge_error.code, 'StoreUnavailable')

if __name__ == '__main__':
    unittest.main()
