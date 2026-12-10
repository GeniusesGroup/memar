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
SOURCE_ID = specimen(0x96)
TARGET_ID = specimen(0x97)
EDGE_ID = specimen(0x98)


class Type_Definition:

    def __init__(self, identifier: bytes) -> None:
        self.type_id = identifier


class String_Value:

    def __init__(self, identifier: bytes, value: str = '') -> None:
        self.type_id = identifier
        self.value = value

    def get_type_identifier(self) -> bytes:
        return self.type_id


class String_Codec:

    def encode(self, value: String_Value) -> bytes:
        return value.value.encode('utf-8')

    def decode(self, value: String_Value, encoded: bytes) -> None:
        value.value = encoded.decode('utf-8')


class Runtime_Bindings:

    def __init__(self) -> None:
        self.types = _catalog.Type_Catalog()
        for identifier in (NODE_TYPE, EDGE_TYPE, NAME_TYPE, LABEL_TYPE):
            error = self.types.register(Type_Definition(identifier))
            if error is not None:
                raise AssertionError(error)
        self.codecs = _typed_fields._Graph_Typed_Fields_Codecs(self.types)
        self.new_value_calls = 0
        self.formats = {NAME_TYPE: 'utf-8', LABEL_TYPE: 'utf-8'}
        for identifier in self.formats:
            value_type = self.types.get_by_id(identifier)
            self.codecs.register(identifier, 'utf-8', lambda type_=value_type: self.new_value(type_), String_Codec())

    def resolve_type(self, identifier: bytes):
        return self.types.get_by_id(identifier)

    def new_value(self, value_type: Type_Definition) -> String_Value:
        if not isinstance(value_type, Type_Definition):
            raise TypeError('NewValue requires the resolved Type definition')
        if self.types.get_by_id(value_type.type_id) is not value_type:
            raise TypeError('NewValue requires the canonical registered Type definition')
        self.new_value_calls += 1
        return String_Value(value_type.type_id)

    def encode_fields(self, fields) -> bytes:
        encoded = self.codecs.encode_fields(fields, self.formats)
        if isinstance(encoded, _typed_fields.Refused):
            raise ValueError(encoded)
        return encoded

    def decode_fields(self, encoded: bytes):
        decoded = self.codecs.decode_fields(encoded)
        if isinstance(decoded, _typed_fields.Refused):
            raise ValueError(decoded)
        return decoded


class DurableGraphFields(unittest.TestCase):

    def setUp(self) -> None:
        self.scratch = tempfile.TemporaryDirectory(dir=_scratch.suite_scratch())
        self.addCleanup(self.scratch.cleanup)
        self.adapters = []
        self.addCleanup(self.close_adapters)
        self.project = Path(self.scratch.name).resolve() / 'project'
        self.project.mkdir()
        preferences_path = _preferences.preferences_path(self.project)
        preferences_path.write_text(
            f'name: field-persistence\n{_preferences.BLOCK_KEY}:\n  memory: graph=files\n',
            encoding='utf-8', newline='\n',
        )

    def open_graph(self, runtime: Runtime_Bindings):
        bind = _filesystem.bind
        opened_adapters = []

        def capture_adapter(project, class_name):
            adapter = bind(project, class_name)
            opened_adapters.append(adapter)
            return adapter

        with unittest.mock.patch.object(_filesystem, 'bind', side_effect=capture_adapter):
            graph = _memory.open_graph(self.project, _record.Needs(), GRAPH_ID, runtime)
        self.assertIsInstance(graph, _graph.Graph_Store)
        self.assertEqual(len(opened_adapters), 1)
        adapter = opened_adapters[0]
        self.adapters.append(adapter)
        return graph, adapter

    def close_adapters(self) -> None:
        for adapter in self.adapters:
            adapter.close()
        self.adapters.clear()

    def close_adapter(self, adapter) -> None:
        if adapter in self.adapters:
            self.adapters.remove(adapter)
        adapter.close()

    def close_graph_and_adapter(self, graph, adapter) -> None:
        graph.close()
        self.close_adapter(adapter)

    def test_nonempty_string_fields_survive_files_reopen_with_fresh_runtime(self) -> None:
        writer_runtime = Runtime_Bindings()
        writer, writer_adapter = self.open_graph(writer_runtime)
        source = _graph.Graph_Node(Type_Definition(NODE_TYPE), SOURCE_ID)
        target = _graph.Graph_Node(Type_Definition(NODE_TYPE), TARGET_ID)
        values = (String_Value(NAME_TYPE, 'report'), String_Value(LABEL_TYPE, 'persisted'))
        edge = _graph.Graph_Edge(Type_Definition(EDGE_TYPE), EDGE_ID, values)

        self.assertIsNone(writer.AddNode(source))
        self.assertIsNone(writer.AddNode(target))
        self.assertIsNone(writer.AddEdge(_graph.Graph_Slice(source, edge, target)))
        writer_medium = writer_adapter._medium
        writer.close()
        self.close_adapter(writer_adapter)

        reader_runtime = Runtime_Bindings()
        self.assertIsNot(reader_runtime.types, writer_runtime.types)
        reader, reader_adapter = self.open_graph(reader_runtime)
        self.assertIsNot(reader_adapter._medium, writer_medium)
        self.addCleanup(self.close_graph_and_adapter, reader, reader_adapter)
        restored_slice, error = reader.GetSliceForEdge(EDGE_ID)

        self.assertIsNone(error)
        restored = tuple(restored_slice.GetEdge().GetFields())
        self.assertEqual([(value.type_id, value.value) for value in restored], [
            (NAME_TYPE, 'report'), (LABEL_TYPE, 'persisted'),
        ])
        self.assertIsNot(restored[0], values[0])
        self.assertIsNot(restored[1], values[1])
        self.assertEqual(reader_runtime.new_value_calls, 2)
        self.assertEqual(writer_runtime.new_value_calls, 0)


if __name__ == '__main__':
    unittest.main()
