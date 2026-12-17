#!/usr/bin/env python3
# For license and copyright information please see the LEGAL file in the code repository
from __future__ import annotations
from importlib import import_module
from pathlib import Path
from secrets import token_hex
import sys
import unittest
from unittest.mock import patch

TOP = next(p for p in Path(__file__).resolve().parents if (p / 'modules-plugable').is_dir() and (p / 'bundles').is_dir())
for path in (TOP / 'bundles' / 'memar' / 'services', TOP):
    if str(path) not in sys.path:
        sys.path.insert(0, str(path))
sys.dont_write_bytecode = True
_files = import_module('bundles.memar_adaptor.fs.services.store_adapter.filesystem')
_scratch = import_module('modules.process.test.services.test_scratch')
_json = import_module('modules-plugable.computer.memory.parts.formats.json.format')
TIER = 'integration'
BUDGET_SECONDS = 30
IDENTITY = bytes.fromhex('0190000000007000800000000000000a')

class FilesystemMemory(unittest.TestCase):

    def setUp(self) -> None:
        self.folder = _scratch.suite_scratch() / ('filesystem-memory-' + token_hex(8))
        self.binding = _files.Filesystem_Memory_Binding(self.folder / 'project', memory_root=self.folder / 'memory')
        self.engines = []

    def medium(self):
        engine = _files._Medium(self.binding)
        self.engines.append(engine)
        return engine

    def tearDown(self) -> None:
        for engine in self.engines:
            engine.close()
        self.binding.close()
        if self.folder.exists():
            _scratch.remove_tree(self.folder)

    def test_record_parts_share_a_node_file_and_survive_reopening(self) -> None:
        first = self.medium()
        task, timeline = IDENTITY + b'task', IDENTITY + b'timeline'
        self.assertTrue(first.commit(first.snapshot(), ((task, b'T'), (timeline, b'L'))))
        file = first.file_for(task)
        self.assertEqual(file.resource_key(), first.file_for(timeline).resource_key())
        self.assertEqual(_json.JSON_Memory_Parts_Format().unpack(file.get_file_data()), {b'task': b'T', b'timeline': b'L'})
        self.assertEqual(self.medium().snapshot().get((task, timeline)), (b'T', b'L'))

    def test_independent_handles_detect_conflicts_and_refresh(self) -> None:
        first, second = self.medium(), self.medium()
        before = second.snapshot()
        self.assertTrue(first.commit(first.snapshot(), ((IDENTITY + b'task', b'first'),)))
        self.assertFalse(second.commit(before, ((IDENTITY + b'task', b'stale'),)))
        self.assertEqual(second.snapshot().get((IDENTITY + b'task',)), (b'first',))

    def test_interrupted_state_save_replays_journal(self) -> None:
        first = self.medium()
        key = IDENTITY + b'task'
        with patch.object(first, '_save_state', side_effect=OSError('interrupted')):
            with self.assertRaises(OSError):
                first.commit(first.snapshot(), ((key, b'committed'),))
        self.assertTrue(first._journal_file().exists())
        recovered = self.medium()
        self.assertEqual(recovered.snapshot().get((key,)), (b'committed',))
        self.assertFalse(recovered._journal_file().exists())

    def test_invalid_legacy_relation_does_not_create_a_journal(self) -> None:
        engine = self.medium()
        key = _files._m_graph_files.graph_address(_files._m_graph_files.TAG_COMPACT, IDENTITY, b'bad')
        with self.assertRaises(_files._m_errors.BadBody):
            engine.commit(engine.snapshot(), ((key, b'invalid'),))
        self.assertFalse(engine._journal_file().exists())

    def test_record_json_values_are_opaque(self) -> None:
        engine = self.medium()
        key = IDENTITY + b'task'
        value = b'{"Title":"x","Items":[]}'
        self.assertTrue(engine.commit(engine.snapshot(), ((key, value),)))
        self.assertEqual(self.medium().snapshot().get((key,)), (value,))

    def test_per_edge_values_and_layout_guards_survive_reopening(self) -> None:
        engine = self.medium()
        graph = _files._m_graph_files
        relation = bytes.fromhex('0190000000007000800000000000000b')
        marker = graph.graph_address(graph.TAG_LAYOUT, IDENTITY, relation)
        outbound = graph.graph_address(graph.TAG_PER_EDGE, IDENTITY, relation) + (1).to_bytes(8, 'big')
        inbound = graph.graph_address(graph.TAG_IN_PER_EDGE, IDENTITY, relation) + (2).to_bytes(8, 'big')
        revision = b'\x02' + (7).to_bytes(8, 'big')
        writes = ((marker, revision), (outbound, b'out'), (inbound, b'in'))
        self.assertTrue(engine.commit(engine.snapshot(), writes))
        reopened = self.medium()
        self.assertEqual(reopened.snapshot().get((marker, outbound, inbound)), (revision, b'out', b'in'))
        for key, value in writes:
            self.assertEqual(reopened.file_for(key).get_fresh_file_data(), value)

    def test_core_graph_and_catalog_keys_remain_raw_addresses(self) -> None:
        engine = self.medium()
        graph_key = b'\x01graph/core/v1/' + IDENTITY + b'/R'
        catalog_key = b'\x00memar/graph-catalog/revision/v1'
        self.assertTrue(engine.commit(engine.snapshot(), ((graph_key, b'graph'), (catalog_key, b'catalog'))))
        self.assertEqual(engine.file_for(graph_key).get_file_data(), b'graph')
        self.assertEqual(engine.file_for(catalog_key).get_file_data(), b'catalog')
        self.assertEqual(self.medium().snapshot().get((graph_key, catalog_key)), (b'graph', b'catalog'))

    def test_binding_identity_and_path_encoding(self) -> None:
        same = _files.Filesystem_Memory_Binding(self.folder / 'other', memory_root=self.folder / 'memory')
        other = _files.Filesystem_Memory_Binding(self.folder / 'other', memory_root=self.folder / 'different')
        self.assertTrue(self.binding.same_binding(same))
        self.assertFalse(self.binding.same_binding(other))
        path = _files.Filesystem_Memory_Path()
        relative = str(path.relative_path(IDENTITY + b'task', 4, True))
        self.assertEqual(relative, '0190/19730727-T025950.684291072Z-800000000000000A')
        self.assertEqual(path.file_identity(relative), (IDENTITY, True))

if __name__ == '__main__':
    unittest.main()
