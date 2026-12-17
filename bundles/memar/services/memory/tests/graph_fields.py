#!/usr/bin/env python3
# For license and copyright information please see the LEGAL file in the code repository
from __future__ import annotations
TIER = 'system'
BUDGET_SECONDS = 60
COST = {'subprocesses': 0, 'writes_files': True, 'clock_waits': False}
SUBJECT = 'Durable Graph Fields persistence'
import sys
import tempfile
import unittest
import unittest.mock
from importlib import import_module
from pathlib import Path

TESTS = Path(__file__).resolve().parent
SCRIPTS = next((path for path in TESTS.parents if path.name == 'memar' and path.parent.name == 'bundles'))
TOP = SCRIPTS.parent.parent
for folder in (TOP, SCRIPTS, SCRIPTS / 'services'):
    if str(folder) not in sys.path:
        sys.path.insert(0, str(folder))
sys.dont_write_bytecode = True

from modules.identity.identifier.spelling import specimen

_scratch = import_module('modules.process.test.services.test_scratch')
_catalog = import_module('modules.math.type.types')
_graph = import_module('modules.math.graph.graph')
_typed_fields = import_module('modules-plugable.math.graph.typed_fields')
_preferences = import_module('modules.computer.software.edges.manifest.services.preferences')
_memory = import_module('bundles.memar.services.memory.memory')
_record = import_module('modules-plugable.computer.memory.record.record')
_filesystem = import_module('bundles.memar_adaptor.fs.services.store_adapter.filesystem')

GRAPH_ID = specimen(0x91)
NODE_TYPE = specimen(0x92)
EDGE_TYPE = specimen(0x93)
NAME_TYPE = specimen(0x94)
LABEL_TYPE = specimen(0x95)
STRING_TYPE = specimen(0x99)
SOURCE_ID = specimen(0x96)
TARGET_ID = specimen(0x97)
EDGE_ID = specimen(0x98)


class Type_Definition:

    def __init__(self, identifier: bytes, parent_type_identifier: bytes | None = None) -> None:
        self.type_id = identifier
        self.parent_type_identifier = parent_type_identifier


class String_Value:

    def __init__(self, identifier: bytes, value: str = '') -> None:
        self.type_id = identifier
        self.value = value

    def get_type_identifier(self) -> bytes:
        return self.type_id


class String_Field:

    def __init__(self, identifier: bytes, parent_type_identifier: bytes, value: String_Value) -> None:
        self.type_id = identifier
        self.parent_type_identifier = parent_type_identifier
        self.value = value

    def get_type_identifier(self) -> bytes:
        return self.type_id

    def Get__ParentTypeIdentifier(self) -> bytes:
        return self.parent_type_identifier

    def Get(self) -> String_Value:
        return self.value


class String_Codec:

    def encode(self, value: String_Value) -> bytes:
        return value.value.encode('utf-8')

    def decode(self, value: String_Value, encoded: bytes) -> None:
        value.value = encoded.decode('utf-8')


class Runtime_Bindings:

    def __init__(self) -> None:
        self.types = _catalog.Type_Catalog()
        definitions = (
            Type_Definition(NODE_TYPE),
            Type_Definition(EDGE_TYPE),
            Type_Definition(NAME_TYPE, STRING_TYPE),
            Type_Definition(LABEL_TYPE, STRING_TYPE),
            Type_Definition(STRING_TYPE),
        )
        for definition in definitions:
            error = self.types.register(definition)
            if error is not None:
                raise AssertionError(error)
        self.new_field_calls = 0
        self.codec = String_Codec()

    def resolve_type(self, identifier: bytes):
        return self.types.get_by_id(identifier)

    def new_field(self, variable_type: Type_Definition) -> String_Field:
        if not isinstance(variable_type, Type_Definition):
            raise TypeError('NewField requires the resolved Variable Type')
        if self.types.get_by_id(variable_type.type_id) is not variable_type:
            raise TypeError('NewField requires the canonical Variable Type definition')
        if variable_type.parent_type_identifier != STRING_TYPE:
            raise TypeError('NewField requires a registered String Variable Type')
        self.new_field_calls += 1
        value = String_Value(variable_type.parent_type_identifier)
        return String_Field(variable_type.type_id, variable_type.parent_type_identifier, value)

    def get_write_codec(self, field: String_Field):
        if field.Get__ParentTypeIdentifier() != STRING_TYPE:
            raise TypeError('Field does not declare String as its parent Type')
        return 'utf-8', self.codec

    def get_read_codec(self, field: String_Field, format_name: str):
        if field.Get__ParentTypeIdentifier() != STRING_TYPE or format_name != 'utf-8':
            raise TypeError('No Codec is bound for this Field and format')
        return self.codec


class DurableGraphFields(unittest.TestCase):

    def setUp(self) -> None:
        self.scratch = tempfile.TemporaryDirectory(dir=_scratch.suite_scratch())
        self.addCleanup(self.scratch.cleanup)
        self.project = Path(self.scratch.name).resolve() / 'project'
        self.project.mkdir()
        preferences_path = _preferences.preferences_path(self.project)
        preferences_path.write_text(
            f'name: field-persistence\n{_preferences.BLOCK_KEY}:\n  memory: graph=files\n',
            encoding='utf-8', newline='\n',
        )

    def open_graph(self, runtime: Runtime_Bindings):
        graph = _memory.open_graph(self.project, _record.Needs(), GRAPH_ID, runtime)
        self.assertNotIsInstance(graph, _memory.OpenRefused)
        self.assertEqual(graph.GetGraphIdentifier(), GRAPH_ID)
        return graph

    def test_nonempty_string_fields_survive_files_reopen_with_fresh_runtime(self) -> None:
        writer_runtime = Runtime_Bindings()
        writer = self.open_graph(writer_runtime)
        source = _graph.Graph_Node(Type_Definition(NODE_TYPE), SOURCE_ID)
        target = _graph.Graph_Node(Type_Definition(NODE_TYPE), TARGET_ID)
        values = (String_Field(NAME_TYPE, STRING_TYPE, String_Value(STRING_TYPE, 'report')), String_Field(LABEL_TYPE, STRING_TYPE, String_Value(STRING_TYPE, 'persisted')))
        edge = _graph.Graph_Edge(Type_Definition(EDGE_TYPE), EDGE_ID, values)

        self.assertIsNone(writer.AddNode(source))
        self.assertIsNone(writer.AddNode(target))
        self.assertIsNone(writer.AddEdge(_graph.Graph_Slice(source, edge, target)))
        writer.close()

        reader_runtime = Runtime_Bindings()
        self.assertIsNot(reader_runtime.types, writer_runtime.types)
        reader = self.open_graph(reader_runtime)
        self.addCleanup(reader.close)
        restored_slice, error = reader.GetSliceForEdge(EDGE_ID)

        self.assertIsNone(error)
        restored = tuple(restored_slice.GetEdge().GetFields())
        self.assertEqual([(field.type_id, field.Get__ParentTypeIdentifier(), field.Get().type_id, field.Get().value) for field in restored], [
            (NAME_TYPE, STRING_TYPE, STRING_TYPE, 'report'),
            (LABEL_TYPE, STRING_TYPE, STRING_TYPE, 'persisted'),
        ])
        self.assertIsNot(restored[0], values[0])
        self.assertIsNot(restored[1], values[1])
        self.assertIsNot(restored[0].Get(), values[0].Get())
        self.assertIsNot(restored[1].Get(), values[1].Get())
        self.assertEqual(reader_runtime.new_field_calls, 2)
        self.assertEqual(writer_runtime.new_field_calls, 0)


if __name__ == '__main__':
    unittest.main()
