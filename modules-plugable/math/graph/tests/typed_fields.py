# For license and copyright information please see the LEGAL file in the code repository
from __future__ import annotations
TIER = 'unit'
BUDGET_SECONDS = 60
COST = {'subprocesses': 0, 'writes_files': False, 'clock_waits': False}
SUBJECT = 'Graph typed Field persistence'
import sys
import unittest
from importlib import import_module
from pathlib import Path
TESTS = Path(__file__).resolve().parent
TOP = next((p for p in TESTS.parents if (p / 'modules-plugable').is_dir() and (p / 'bundles').is_dir()))
sys.path.insert(0, str(TOP))
sys.dont_write_bytecode = True
from modules.identity.identifier.spelling import specimen
_m_store = import_module('modules.computer.memory.store.protocol.store')
_m_volatile = import_module('modules.computer.memory.volatile.volatile')
_m_graph = import_module('modules-plugable.math.graph.graph')
_m_types = import_module('modules.computer.types.types')
_m_fields = import_module('modules-plugable.math.graph.typed_fields')
Refused = _m_store.Refused
Types = _m_types.Types
Volatile = _m_volatile.Volatile
Graph_Store = _m_graph.Graph_Store
Graph_PutEdge = _m_graph.Graph_PutEdge
Graph_GetSideQuery = _m_graph.Graph_GetSideQuery
Graph_Field_Codecs = _m_fields._Graph_Field_Codecs
REL = specimen(0xa1)
REV = specimen(0xa2)
STRING = specimen(0xf1)
FROM = specimen(0xaa)
TO = specimen(0xbb)

class String_Field:
    type_id = STRING

    def __init__(self, value: str = '') -> None:
        self.value = value

class String_Type:
    # The registered Type definition is distinct from each value-bearing Field instance.
    type_id = STRING

class String_Codec:
    def __init__(self, encoding: str) -> None:
        self.encoding = encoding

    def encode(self, field: String_Field) -> bytes:
        return field.value.encode(self.encoding)

    def decode(self, field: String_Field, source: bytes) -> None:
        field.value = source.decode(self.encoding)

def system(formats: tuple[str, ...] = ('utf-8', 'utf-16-le')):
    types = Types()
    types.register(String_Type())
    codecs = Graph_Field_Codecs(types)
    for name in formats:
        codecs.register(STRING, name, String_Field, String_Codec(name))
    store = Volatile()
    graph = Graph_Store(store, _m_graph.LAYOUT_COMPACT)
    return graph, codecs, types, store

class TypedFieldPersistence(unittest.TestCase):

    def test_string_field_round_trips_from_a_fresh_receiver_through_graph_storage(self) -> None:
        graph, codecs, types, store = system()
        original = String_Field('capsule string')
        fields = codecs.encode_fields((original,), {STRING: 'utf-8'})
        ref = graph.put_edge(Graph_PutEdge(_m_graph.LAYOUT_COMPACT, FROM, REL, TO, REV, fields))
        self.assertIsInstance(ref, bytes)
        reopened_graph = Graph_Store(store, _m_graph.LAYOUT_COMPACT)
        stored = reopened_graph.get_side(Graph_GetSideQuery(FROM, REL, TO))
        self.assertTrue(stored.Found)
        restoring_codecs = Graph_Field_Codecs(types)
        restoring_codecs.register(STRING, 'utf-8', String_Field, String_Codec('utf-8'))
        restored = restoring_codecs.decode_fields(stored.Fields)
        self.assertEqual(len(restored), 1)
        self.assertIsInstance(types.get_by_id(STRING), String_Type)
        self.assertIsNot(types.get_by_id(STRING), original)
        self.assertIsInstance(restored[0], String_Field)
        self.assertIsNot(restored[0], original)
        self.assertEqual(restored[0].value, 'capsule string')

    def test_field_type_can_select_two_formats_without_changing_its_identity(self) -> None:
        graph, codecs, _, _ = system()
        for index, name in enumerate(('utf-8', 'utf-16-le')):
            with self.subTest(format=name):
                original = String_Field('value ' + str(index))
                fields = codecs.encode_fields((original,), {STRING: name})
                to = TO + bytes([index])
                graph.put_edge(Graph_PutEdge(_m_graph.LAYOUT_COMPACT, FROM, REL, to, REV, fields))
                stored = graph.get_side(Graph_GetSideQuery(FROM, REL, to))
                restored = codecs.decode_fields(stored.Fields)
                self.assertEqual(restored[0].type_id, STRING)
                self.assertEqual(restored[0].value, original.value)

    def test_unknown_type_or_format_and_malformed_payload_are_refused(self) -> None:
        _, codecs, _, _ = system(('utf-8',))
        self.assertIsInstance(codecs.encode_fields((String_Field('x'),), {STRING: 'unknown'}), Refused)
        self.assertIsInstance(codecs.decode_fields(b'{"not-an-identifier":{}}'), Refused)
        unknown = specimen(0xf2).hex()
        spelling = '-'.join((unknown[:8], unknown[8:12], unknown[12:16], unknown[16:20], unknown[20:]))
        self.assertIsInstance(codecs.decode_fields(('{"' + spelling + '":{}}').encode()), Refused)

if __name__ == '__main__':
    unittest.main()
