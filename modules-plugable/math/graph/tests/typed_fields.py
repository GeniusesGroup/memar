# For license and copyright information please see the LEGAL file in the code repository
from __future__ import annotations
TIER = 'unit'
BUDGET_SECONDS = 60
COST = {'subprocesses': 0, 'writes_files': False, 'clock_waits': False}
SUBJECT = 'Graph typed Variable persistence'
import sys
import json
import unittest
from importlib import import_module
from pathlib import Path
TESTS = Path(__file__).resolve().parent
TOP = next((p for p in TESTS.parents if (p / 'modules-plugable').is_dir() and (p / 'bundles').is_dir()))
sys.path.insert(0, str(TOP))
sys.dont_write_bytecode = True
from modules.identity.identifier.spelling import specimen, text
_m_store = import_module('modules.computer.memory.store.protocol.store')
_m_volatile = import_module('modules.computer.memory.volatile.volatile')
_m_graph = import_module('modules-plugable.math.graph.graph')
_m_types = import_module('modules.computer.types.types')
_m_variables = import_module('modules-plugable.math.graph.typed_fields')
Refused = _m_store.Refused
Types = _m_types.Types
Volatile = _m_volatile.Volatile
Graph_Store = _m_graph.Graph_Store
Graph_PutEdge = _m_graph.Graph_PutEdge
Graph_GetSideQuery = _m_graph.Graph_GetSideQuery
Graph_Variable_Codecs = _m_variables._Graph_Variable_Codecs
REL = specimen(0xa1)
REV = specimen(0xa2)
STRING = specimen(0xf1)
NAME_DECLARATION = specimen(0xb1)
LABEL_DECLARATION = specimen(0xb2)
FROM = specimen(0xaa)
TO = specimen(0xbb)

class String_Type:
    type_id = STRING

class String_Declaration:
    def __init__(self, type_id: bytes) -> None:
        self.type_id = type_id

    def get_declared_value_type_identifier(self) -> bytes:
        return STRING

class String_Value:
    type_id = STRING

    def __init__(self, value: str = '') -> None:
        self.value = value

class String_Variable:
    def __init__(self, declaration_type_id: bytes, variable_id: bytes, value: String_Value) -> None:
        self.type_id = declaration_type_id
        self.variable_id = variable_id
        self.value = value

class String_Codec:
    def __init__(self, encoding: str) -> None:
        self.encoding = encoding

    def encode(self, value: String_Value) -> bytes:
        return value.value.encode(self.encoding)

    def decode(self, value: String_Value, source: bytes) -> None:
        value.value = source.decode(self.encoding)

def system(formats: tuple[str, ...] = ('utf-8', 'utf-16-le')):
    types = Types()
    types.register(String_Type())
    types.register(String_Declaration(NAME_DECLARATION))
    types.register(String_Declaration(LABEL_DECLARATION))
    codecs = Graph_Variable_Codecs(types)
    factories = {
        NAME_DECLARATION: lambda variable_id, value: String_Variable(NAME_DECLARATION, variable_id, value),
        LABEL_DECLARATION: lambda variable_id, value: String_Variable(LABEL_DECLARATION, variable_id, value),
    }
    for declaration_id, new_variable in factories.items():
        for name in formats:
            codecs.register(
                declaration_id,
                STRING,
                name,
                new_variable,
                lambda variable: variable.value,
                String_Value,
                String_Codec(name),
            )
    store = Volatile()
    graph = Graph_Store(store, _m_graph.LAYOUT_COMPACT)
    return graph, codecs, types, store

class TypedFieldsPersistence(unittest.TestCase):

    def test_string_variable_round_trips_with_declaration_and_runtime_identities(self) -> None:
        graph, codecs, types, store = system()
        original = String_Variable(NAME_DECLARATION, specimen(0xc1), String_Value('capsule string'))
        fields = codecs.encode_fields((original,), {STRING: 'utf-8'})
        ref = graph.put_edge(Graph_PutEdge(_m_graph.LAYOUT_COMPACT, FROM, REL, TO, REV, fields))
        self.assertIsInstance(ref, bytes)
        reopened_graph = Graph_Store(store, _m_graph.LAYOUT_COMPACT)
        stored = reopened_graph.get_side(Graph_GetSideQuery(FROM, REL, TO))
        self.assertTrue(stored.Found)
        restoring_codecs = Graph_Variable_Codecs(types)
        restoring_codecs.register(
            NAME_DECLARATION,
            STRING,
            'utf-8',
            lambda variable_id, value: String_Variable(NAME_DECLARATION, variable_id, value),
            lambda variable: variable.value,
            String_Value,
            String_Codec('utf-8'),
        )
        restored = restoring_codecs.decode_fields(stored.Fields)
        self.assertEqual(len(restored), 1)
        self.assertIsInstance(types.get_by_id(NAME_DECLARATION), String_Declaration)
        self.assertIsInstance(types.get_by_id(STRING), String_Type)
        self.assertIsNot(types.get_by_id(STRING), original.value)
        self.assertIsInstance(restored[0], String_Variable)
        self.assertIsNot(restored[0], original)
        self.assertEqual(restored[0].type_id, NAME_DECLARATION)
        self.assertEqual(restored[0].variable_id, original.variable_id)
        self.assertIsNot(restored[0].value, original.value)
        self.assertEqual(restored[0].value.value, 'capsule string')

    def test_repeated_declarations_keep_each_runtime_variable(self) -> None:
        _, codecs, _, _ = system(('utf-8',))
        variables = (
            String_Variable(NAME_DECLARATION, specimen(0xc2), String_Value('name')),
            String_Variable(NAME_DECLARATION, specimen(0xc3), String_Value('second name')),
            String_Variable(LABEL_DECLARATION, specimen(0xc4), String_Value('label')),
        )
        encoded = codecs.encode_fields(variables, {STRING: 'utf-8'})
        restored = codecs.decode_fields(encoded)
        self.assertEqual(
            [(variable.type_id, variable.variable_id, variable.value.value) for variable in restored],
            [
                (NAME_DECLARATION, specimen(0xc2), 'name'),
                (NAME_DECLARATION, specimen(0xc3), 'second name'),
                (LABEL_DECLARATION, specimen(0xc4), 'label'),
            ],
        )

    def test_value_type_can_select_two_formats_without_changing_type_identity(self) -> None:
        graph, codecs, _, _ = system()
        for index, name in enumerate(('utf-8', 'utf-16-le')):
            with self.subTest(format=name):
                original = String_Variable(NAME_DECLARATION, specimen(0xc4 + index), String_Value('value ' + str(index)))
                fields = codecs.encode_fields((original,), {STRING: name})
                to = TO + bytes([index])
                graph.put_edge(Graph_PutEdge(_m_graph.LAYOUT_COMPACT, FROM, REL, to, REV, fields))
                stored = graph.get_side(Graph_GetSideQuery(FROM, REL, to))
                restored = codecs.decode_fields(stored.Fields)
                self.assertEqual(restored[0].type_id, NAME_DECLARATION)
                self.assertEqual(restored[0].value.type_id, STRING)
                self.assertEqual(restored[0].value.value, original.value.value)

    def test_unknown_declaration_or_value_type_and_malformed_payload_are_refused(self) -> None:
        _, codecs, _, _ = system(('utf-8',))
        unknown_declaration = specimen(0xf2)
        unknown_value_type = specimen(0xf3)
        with self.assertRaises(ValueError):
            codecs.register(unknown_declaration, STRING, 'utf-8', String_Variable, lambda variable: variable.value, String_Value, String_Codec('utf-8'))
        with self.assertRaises(ValueError):
            codecs.register(NAME_DECLARATION, unknown_value_type, 'utf-8', String_Variable, lambda variable: variable.value, String_Value, String_Codec('utf-8'))
        self.assertIsInstance(codecs.decode_fields(b'{"not-an-identifier":{}}'), Refused)
        unknown = specimen(0xf4)
        malformed = json.dumps([{
            'declaration_type_identifier': text(unknown),
            'variable_identifier': text(specimen(0xc5)),
            'format': 'utf-8',
            'encoded': '',
        }]).encode()
        self.assertIsInstance(codecs.decode_fields(malformed), Refused)

if __name__ == '__main__':
    unittest.main()
