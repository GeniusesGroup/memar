# For license and copyright information please see the LEGAL file in the code repository
from __future__ import annotations
TIER = 'unit'
BUDGET_SECONDS = 60
COST = {'subprocesses': 0, 'writes_files': False, 'clock_waits': False}
SUBJECT = 'Graph typed Variable persistence'
import sys
import json
import base64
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
_m_types = import_module('modules.math.type.types')
_m_variables = import_module('modules-plugable.math.graph.typed_fields')
Refused = _m_store.Refused
Types = _m_types.Type_Catalog
Volatile = _m_volatile.Volatile
Graph_Store = _m_graph.Graph_Store
Graph_PutEdge = _m_graph.Graph_PutEdge
Graph_GetSideQuery = _m_graph.Graph_GetSideQuery
Graph_Typed_Fields_Codecs = _m_variables._Graph_Typed_Fields_Codecs
REL = specimen(0xa1)
REV = specimen(0xa2)
STRING = specimen(0xf1)
NAME_TYPE = specimen(0xb1)
LABEL_TYPE = specimen(0xb2)
LEGACY_NAME_DECLARATION = specimen(0xb3)
LEGACY_LABEL_DECLARATION = specimen(0xb4)
FROM = specimen(0xaa)
TO = specimen(0xbb)


class String_Type:
    type_id = STRING


class Variable_Type:
    def __init__(self, type_id: bytes) -> None:
        self.type_id = type_id


class Legacy_String_Declaration:
    def __init__(self, type_id: bytes) -> None:
        self.type_id = type_id

    def get_declared_value_type_identifier(self) -> bytes:
        return STRING


class String_Value:
    def __init__(self, type_id: bytes, value: str = '') -> None:
        self.type_id = type_id
        self.value = value

    def get_type_identifier(self) -> bytes:
        return self.type_id


class String_Codec:
    def __init__(self, encoding: str) -> None:
        self.encoding = encoding

    def encode(self, value: String_Value) -> bytes:
        return value.value.encode(self.encoding)

    def decode(self, value: String_Value, source: bytes) -> None:
        value.value = source.decode(self.encoding)


def system(formats: tuple[str, ...] = ('utf-8', 'utf-16-le')):
    types = Type_Catalog()
    types.register(String_Type())
    types.register(Variable_Type(NAME_TYPE))
    types.register(Variable_Type(LABEL_TYPE))
    types.register(Legacy_String_Declaration(LEGACY_NAME_DECLARATION))
    types.register(Legacy_String_Declaration(LEGACY_LABEL_DECLARATION))
    codecs = Graph_Typed_Fields_Codecs(types)
    for type_id in (NAME_TYPE, LABEL_TYPE):
        for name in formats:
            codecs.register(type_id, name, lambda id_=type_id: String_Value(id_), String_Codec(name))
    for declaration_id, target_id in ((LEGACY_NAME_DECLARATION, NAME_TYPE), (LEGACY_LABEL_DECLARATION, LABEL_TYPE)):
        for name in formats:
            codecs.register_legacy(
                declaration_id, STRING, target_id, name,
                lambda id_=target_id: String_Value(id_), String_Codec(name),
            )
    store = Volatile()
    graph = Graph_Store(store, _m_graph.LAYOUT_COMPACT)
    return graph, codecs, types, store


class TypedFieldsPersistence(unittest.TestCase):

    def test_typed_values_round_trip_through_graph_store_without_existing_receiver(self) -> None:
        graph, codecs, types, store = system()
        original = String_Value(NAME_TYPE, 'capsule string')
        fields = codecs.encode_fields((original,), {NAME_TYPE: 'utf-8'})
        payload = json.loads(fields)
        self.assertEqual(set(payload[0]), {'type_identifier', 'format', 'encoded'})
        self.assertEqual(payload[0]['type_identifier'], text(NAME_TYPE))
        ref = graph.put_edge(Graph_PutEdge(_m_graph.LAYOUT_COMPACT, FROM, REL, TO, REV, fields))
        self.assertIsInstance(ref, bytes)
        reopened_graph = Graph_Store(store, _m_graph.LAYOUT_COMPACT)
        stored = reopened_graph.get_side(Graph_GetSideQuery(FROM, REL, TO))
        self.assertTrue(stored.Found)
        restored = codecs.decode_fields(stored.Fields)
        self.assertEqual(len(restored), 1)
        self.assertIsInstance(types.get_by_id(NAME_TYPE), Variable_Type)
        self.assertIsInstance(types.get_by_id(STRING), String_Type)
        self.assertIsInstance(restored[0], String_Value)
        self.assertIsNot(restored[0], original)
        self.assertEqual(restored[0].type_id, NAME_TYPE)
        self.assertEqual(restored[0].value, 'capsule string')

    def test_repeated_type_ids_are_valid_collection_members(self) -> None:
        _, codecs, _, _ = system(('utf-8',))
        values = (String_Value(NAME_TYPE, 'name'), String_Value(NAME_TYPE, 'second name'),
                  String_Value(LABEL_TYPE, 'label'))
        restored = codecs.decode_fields(codecs.encode_fields(values, {NAME_TYPE: 'utf-8', LABEL_TYPE: 'utf-8'}))
        self.assertEqual([(each.type_id, each.value) for each in restored], [
            (NAME_TYPE, 'name'), (NAME_TYPE, 'second name'), (LABEL_TYPE, 'label')])

    def test_type_can_select_two_formats_without_changing_its_identity(self) -> None:
        graph, codecs, _, _ = system()
        for index, name in enumerate(('utf-8', 'utf-16-le')):
            with self.subTest(format=name):
                original = String_Value(NAME_TYPE, 'value ' + str(index))
                fields = codecs.encode_fields((original,), {NAME_TYPE: name})
                to = TO + bytes([index])
                graph.put_edge(Graph_PutEdge(_m_graph.LAYOUT_COMPACT, FROM, REL, to, REV, fields))
                stored = graph.get_side(Graph_GetSideQuery(FROM, REL, to))
                restored = codecs.decode_fields(stored.Fields)
                self.assertEqual(restored[0].type_id, NAME_TYPE)
                self.assertEqual(restored[0].value, original.value)

    def test_old_declaration_value_payload_uses_explicit_conversion_binding(self) -> None:
        _, codecs, _, _ = system(('utf-8',))
        payload = json.dumps([{
            'declaration_type_identifier': text(LEGACY_NAME_DECLARATION),
            'variable_identifier': text(specimen(0xc7)),
            'format': 'utf-8',
            'encoded': base64.b64encode(b'legacy string').decode('ascii'),
        }], separators=(',', ':'), sort_keys=True).encode('utf-8')
        restored = codecs.decode_fields(payload)
        self.assertEqual([(each.type_id, each.value) for each in restored], [(NAME_TYPE, 'legacy string')])

    def test_unknown_type_or_malformed_payload_is_refused(self) -> None:
        _, codecs, _, _ = system(('utf-8',))
        unknown = specimen(0xf4)
        with self.assertRaises(ValueError):
            codecs.register(unknown, 'utf-8', lambda: String_Value(unknown), String_Codec('utf-8'))
        self.assertIsInstance(codecs.decode_fields(b'{"not-an-identifier":{}}'), Refused)
        malformed = json.dumps([{
            'type_identifier': text(NAME_TYPE), 'format': 'utf-8', 'encoded': 'not base64',
        }]).encode()
        self.assertIsInstance(codecs.decode_fields(malformed), Refused)


if __name__ == '__main__':
    unittest.main()
