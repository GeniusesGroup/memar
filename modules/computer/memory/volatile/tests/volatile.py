#!/usr/bin/env python3
# For license and copyright information please see the LEGAL file in the code repository
from __future__ import annotations

import unittest
from modules.computer.memory.volatile.volatile import Volatile, is_volatile_graph


class VolatileBindings(unittest.TestCase):
    def test_handles_share_only_their_own_memory(self):
        first = Volatile()
        second = first.open()
        separate = Volatile()
        record = first.open_record()
        reader = second.open_record()
        other = separate.open_record()
        key = b'x' * 16 + b'body'
        from importlib import import_module
        record_api = import_module('modules-plugable.computer.memory.record.record')
        record.batch(((key, record_api.ABSENT),), ((key, b'value'),))
        self.assertEqual(reader.get((key,))[0].value, b'value')
        self.assertEqual(other.get((key,))[0], record_api.ABSENT)

    def test_legacy_graph_binding_is_identifiable(self):
        graph_module = __import__('importlib').import_module('modules-plugable.math.graph.graph')
        graph = Volatile().open_legacy_graph(graph_module.LAYOUT_COMPACT)
        self.assertTrue(is_volatile_graph(graph))

    def test_snapshot_is_immutable_and_stale_commit_is_refused(self):
        from modules.computer.memory.volatile.volatile import _Memory
        memory = _Memory()
        before = memory.snapshot()
        self.assertTrue(memory.commit(before, ((b'a', b'one'), (b'b', b'two'))))
        self.assertEqual(before.get((b'a', b'b')), (None, None))
        self.assertFalse(memory.commit(before, ((b'a', b'three'),)))
        self.assertEqual(memory.snapshot().get((b'a', b'b')), (b'one', b'two'))


if __name__ == '__main__':
    unittest.main()
