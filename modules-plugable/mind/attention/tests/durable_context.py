#!/usr/bin/env python3
# For license and copyright information please see the LEGAL file in the code repository
from __future__ import annotations
from importlib import import_module
import hashlib
import sys
import unittest
from pathlib import Path
TESTS = Path(__file__).resolve().parent
SCRIPTS = next(p for p in TESTS.parents if (p / 'modules-plugable').is_dir() and (p / 'bundles').is_dir()) / 'bundles' / 'memar'
sys.path.insert(0, str(SCRIPTS / 'services'))
sys.path.insert(1, str(SCRIPTS))
sys.path.insert(2, str(SCRIPTS.parent.parent))
sys.dont_write_bytecode = True
BUDGET_SECONDS = 10
_m_entity = import_module('modules.knowledge.content.primitive.addressable_entity')
AddressableEntity = _m_entity.AddressableEntity
PathLocatorRefused = _m_entity.PathLocatorRefused
_m_comp = import_module('modules-plugable.mind.attention.protocol.composition')
CompositionEntry = _m_comp.CompositionEntry
OrderedComposition = _m_comp.OrderedComposition
CompositionVersion = _m_comp.CompositionVersion
LAYER_STABLE = _m_comp.LAYER_STABLE
LAYER_SESSION = _m_comp.LAYER_SESSION
CompositionStore = _m_comp.CompositionStore
_m_resolve = import_module('modules-plugable.mind.attention.services.resolve_composition')
ResolveComposition = _m_resolve.ResolveComposition
_m_bind = import_module('modules-plugable.management.agency.services.bind_takeup')
BindTakeup = _m_bind.BindTakeup
_m_invalidate = import_module('modules-plugable.mind.attention.services.invalidate_composition')
InvalidateComposition = _m_invalidate.InvalidateComposition
_m_serialize = import_module('modules-plugable.mind.transform.widgets.serialize_for_intelligence.serialize_for_intelligence')
SerializeForIntelligence = _m_serialize.SerializeForIntelligence
_m_compose = import_module('modules-plugable.mind.attention.widgets.context_compose.context_compose')
ContextCompose = _m_compose.ContextCompose
_m_prefix = import_module('modules-plugable.mind.transform.adapters.prefix_cache')
MemoryPrefixCache = _m_prefix.MemoryPrefixCache
_m_kv = import_module('modules-plugable.mind.transform.adapters.durable_kv')
MemoryDurableKV = _m_kv.MemoryDurableKV
FileDurableKV = _m_kv.FileDurableKV
_m_light = import_module('modules-plugable.mind.transform.adapters.light_model')
StubLightModel = _m_light.StubLightModel

def _entry(document: str, section: str, layer: str, mark: bytes) -> CompositionEntry:
    return CompositionEntry(AddressableEntity.of(document, section), layer, mark)

def _composition(*entries: CompositionEntry) -> OrderedComposition:
    return OrderedComposition(list(entries))

class ResolveOrder(unittest.TestCase):

    def test_resolve_returns_the_same_ordered_entries_for_a_version(self) -> None:
        store = CompositionStore()
        resolve = ResolveComposition(store)
        bind = BindTakeup(store, resolve)
        entries = [_entry('docs/a.md', 'abstract', LAYER_STABLE, b'\x01' * 32), _entry('docs/b.md', 'body', LAYER_STABLE, b'\x02' * 32), _entry('plan', '', LAYER_SESSION, b'\x03' * 32)]
        composition = _composition(*entries)
        version = store.put(composition)
        binding, err = bind.bind('principal-1', version, None, False)
        self.assertIsNone(err)
        self.assertEqual(binding.version, version)
        found, err = resolve.resolve(version)
        self.assertIsNone(err)
        self.assertEqual([e.locator for e in found.entries], [e.locator for e in entries])
        self.assertEqual([e.layer for e in found.entries], [e.layer for e in entries])
        self.assertEqual([e.mark for e in found.entries], [e.mark for e in entries])

class PathRefuse(unittest.TestCase):

    def test_addressable_entity_refuses_a_path_shaped_locator(self) -> None:
        with self.assertRaises(PathLocatorRefused):
            AddressableEntity.of(Path('docs/a.md'), 'abstract')
        with self.assertRaises(PathLocatorRefused):
            AddressableEntity.of('docs/a.md', Path('abstract'))

    def test_composition_entry_refuses_a_path_as_locator(self) -> None:
        with self.assertRaises(PathLocatorRefused):
            CompositionEntry(Path('docs/a.md'), LAYER_STABLE, b'\x00' * 32)

class StableByteStability(unittest.TestCase):

    def test_stable_bytes_are_identical_for_the_same_version_with_no_clock_or_nonce(self) -> None:
        store = CompositionStore()
        resolve = ResolveComposition(store)
        bind = BindTakeup(store, resolve)
        bodies = {'docs/a.md#abstract': b'STABLE-A', 'docs/b.md#body': b'STABLE-B', 'session#': b'SESSION'}
        entries = [_entry('docs/a.md', 'abstract', LAYER_STABLE, hashlib.sha256(b'STABLE-A').digest()), _entry('docs/b.md', 'body', LAYER_STABLE, hashlib.sha256(b'STABLE-B').digest()), _entry('session', '', LAYER_SESSION, hashlib.sha256(b'SESSION').digest())]
        version = store.put(_composition(*entries))
        binding, err = bind.bind('p', version, None, False)
        self.assertIsNone(err)
        serialize = SerializeForIntelligence(resolve, body_of=lambda locator: bodies[f'{locator.document}#{locator.section}'])
        first_stable, first_session, first_event, err = serialize.serialize(binding, include_session=True)
        self.assertIsNone(err)
        second_stable, second_session, second_event, err = serialize.serialize(binding, include_session=True)
        self.assertIsNone(err)
        self.assertEqual(first_stable, second_stable)
        self.assertEqual(first_stable, b'STABLE-ASTABLE-B')
        self.assertEqual(first_session, second_session)
        self.assertEqual(first_session, b'SESSION')
        self.assertEqual(first_event, b'')
        self.assertEqual(second_event, b'')
        self.assertNotIn(b'time', first_stable.lower())
        self.assertNotIn(b'nonce', first_stable.lower())

class Invalidate(unittest.TestCase):

    def test_invalidate_by_mark_makes_resolve_refuse_that_version(self) -> None:
        store = CompositionStore()
        resolve = ResolveComposition(store)
        invalidate = InvalidateComposition(store)
        mark = b'\xaa' * 32
        version = store.put(_composition(_entry('docs/a.md', 'abstract', LAYER_STABLE, mark)))
        found, err = resolve.resolve(version)
        self.assertIsNone(err)
        self.assertEqual(found.entry_count(), 1)
        count, err = invalidate.invalidate_by_mark(mark)
        self.assertIsNone(err)
        self.assertEqual(count, 1)
        found, err = resolve.resolve(version)
        self.assertIsNotNone(err)
        self.assertIsNone(found)

class ComposeUsesResolve(unittest.TestCase):

    def test_compose_obtains_ordered_entries_via_resolve(self) -> None:
        store = CompositionStore()
        resolve = ResolveComposition(store)
        bind = BindTakeup(store, resolve)
        calls: list = []
        original = resolve.resolve

        def tracking(version):
            calls.append(version)
            return original(version)
        resolve.resolve = tracking
        widget = ContextCompose(composition_store=store, resolve=resolve, bind=bind)
        self.assertTrue(hasattr(widget, 'bind_and_resolve_entries'))
        entries = [_entry('docs/cognition.md', 'abstract', LAYER_STABLE, b'\x11' * 32), _entry('docs/modeling.practice.md', 'the-modeling-workflow', LAYER_STABLE, b'\x22' * 32)]
        composition = _composition(*entries)
        version = store.put(composition)
        ordered, binding, err = widget.bind_and_resolve_entries('task-1', version)
        self.assertIsNone(err)
        self.assertGreaterEqual(len(calls), 1)
        self.assertEqual(calls[-1], version)
        self.assertEqual([e.locator.document for e in ordered.entries], ['docs/cognition.md', 'docs/modeling.practice.md'])
        self.assertEqual(binding.version, version)

class PrefixCacheAdapter(unittest.TestCase):

    def test_put_then_get_returns_same_prefix_for_composition_version(self) -> None:
        store = CompositionStore()
        version = store.put(_composition(_entry('docs/a.md', 'abstract', LAYER_STABLE, b'\x01' * 32)))
        cache = MemoryPrefixCache()
        err = cache.put_prefix(version, b'STABLE-PREFIX')
        self.assertIsNone(err)
        prefix, found, err = cache.get_prefix(version)
        self.assertIsNone(err)
        self.assertTrue(found)
        self.assertEqual(prefix, b'STABLE-PREFIX')

    def test_get_miss_reports_not_found(self) -> None:
        store = CompositionStore()
        version = store.put(_composition(_entry('docs/a.md', 'abstract', LAYER_STABLE, b'\x01' * 32)))
        cache = MemoryPrefixCache()
        prefix, found, err = cache.get_prefix(version)
        self.assertIsNone(err)
        self.assertFalse(found)
        self.assertEqual(prefix, b'')

class DurableKVAdapter(unittest.TestCase):

    def test_memory_put_then_get_returns_same_bytes_for_composition_version(self) -> None:
        store = CompositionStore()
        version = store.put(_composition(_entry('docs/a.md', 'abstract', LAYER_STABLE, b'\x01' * 32)))
        kv = MemoryDurableKV()
        err = kv.put_bytes(version, b'STABLE-KV')
        self.assertIsNone(err)
        value, found, err = kv.get_bytes(version)
        self.assertIsNone(err)
        self.assertTrue(found)
        self.assertEqual(value, b'STABLE-KV')

    def test_file_put_then_get_returns_same_bytes_for_composition_version(self) -> None:
        import tempfile
        store = CompositionStore()
        version = store.put(_composition(_entry('docs/a.md', 'abstract', LAYER_STABLE, b'\x01' * 32)))
        with tempfile.TemporaryDirectory() as folder:
            kv = FileDurableKV(Path(folder))
            err = kv.put_bytes(version, b'STABLE-FILE')
            self.assertIsNone(err)
            value, found, err = kv.get_bytes(version)
            self.assertIsNone(err)
            self.assertTrue(found)
            self.assertEqual(value, b'STABLE-FILE')

class LightModelAdapter(unittest.TestCase):

    def test_stub_complete_returns_empty_and_is_not_serialize_default(self) -> None:
        stub = StubLightModel()
        completion, err = stub.complete(b'prefix', b'suffix')
        self.assertIsNone(err)
        self.assertEqual(completion, b'')
        serialize = SerializeForIntelligence()
        self.assertIsNone(getattr(serialize, 'light_model', None))

class SerializeCacheConsult(unittest.TestCase):

    def test_serialize_uses_prefix_cache_hit_without_calling_body_of(self) -> None:
        store = CompositionStore()
        resolve = ResolveComposition(store)
        bind = BindTakeup(store, resolve)
        entries = [_entry('docs/a.md', 'abstract', LAYER_STABLE, hashlib.sha256(b'STABLE-A').digest())]
        version = store.put(_composition(*entries))
        binding, err = bind.bind('p', version, None, False)
        self.assertIsNone(err)
        cache = MemoryPrefixCache()
        self.assertIsNone(cache.put_prefix(version, b'CACHED-STABLE'))
        calls: list = []

        def body_of(locator):
            calls.append(locator)
            return b'SHOULD-NOT-RUN'
        serialize = SerializeForIntelligence(resolve, body_of=body_of, prefix_cache=cache)
        stable, session, event, err = serialize.serialize(binding, include_session=False)
        self.assertIsNone(err)
        self.assertEqual(stable, b'CACHED-STABLE')
        self.assertEqual(session, b'')
        self.assertEqual(event, b'')
        self.assertEqual(calls, [])

    def test_serialize_falls_through_prefix_miss_to_durable_kv_hit(self) -> None:
        store = CompositionStore()
        resolve = ResolveComposition(store)
        bind = BindTakeup(store, resolve)
        entries = [_entry('docs/a.md', 'abstract', LAYER_STABLE, hashlib.sha256(b'STABLE-A').digest())]
        version = store.put(_composition(*entries))
        binding, err = bind.bind('p', version, None, False)
        self.assertIsNone(err)
        cache = MemoryPrefixCache()
        kv = MemoryDurableKV()
        self.assertIsNone(kv.put_bytes(version, b'KV-STABLE'))
        calls: list = []

        def body_of(locator):
            calls.append(locator)
            return b'SHOULD-NOT-RUN'
        serialize = SerializeForIntelligence(resolve, body_of=body_of, prefix_cache=cache, durable_kv=kv)
        stable, session, event, err = serialize.serialize(binding, include_session=False)
        self.assertIsNone(err)
        self.assertEqual(stable, b'KV-STABLE')
        self.assertEqual(calls, [])

    def test_serialize_miss_composes_then_fills_prefix_and_kv(self) -> None:
        store = CompositionStore()
        resolve = ResolveComposition(store)
        bind = BindTakeup(store, resolve)
        bodies = {'docs/a.md#abstract': b'STABLE-A'}
        entries = [_entry('docs/a.md', 'abstract', LAYER_STABLE, hashlib.sha256(b'STABLE-A').digest())]
        version = store.put(_composition(*entries))
        binding, err = bind.bind('p', version, None, False)
        self.assertIsNone(err)
        cache = MemoryPrefixCache()
        kv = MemoryDurableKV()
        serialize = SerializeForIntelligence(resolve, body_of=lambda locator: bodies[f'{locator.document}#{locator.section}'], prefix_cache=cache, durable_kv=kv)
        stable, session, event, err = serialize.serialize(binding, include_session=False)
        self.assertIsNone(err)
        self.assertEqual(stable, b'STABLE-A')
        prefix, found, err = cache.get_prefix(version)
        self.assertIsNone(err)
        self.assertTrue(found)
        self.assertEqual(prefix, b'STABLE-A')
        value, found, err = kv.get_bytes(version)
        self.assertIsNone(err)
        self.assertTrue(found)
        self.assertEqual(value, b'STABLE-A')

class ComposeCacheConsult(unittest.TestCase):

    def test_compose_serialize_for_consults_configured_adapters(self) -> None:
        store = CompositionStore()
        resolve = ResolveComposition(store)
        bind = BindTakeup(store, resolve)
        entries = [_entry('docs/a.md', 'abstract', LAYER_STABLE, hashlib.sha256(b'STABLE-A').digest())]
        version = store.put(_composition(*entries))
        binding, err = bind.bind('p', version, None, False)
        self.assertIsNone(err)
        cache = MemoryPrefixCache()
        self.assertIsNone(cache.put_prefix(version, b'COMPOSE-CACHED'))
        widget = ContextCompose(composition_store=store, resolve=resolve, bind=bind, prefix_cache=cache)
        self.assertTrue(hasattr(widget, 'serialize_for'))
        stable, session, event, err = widget.serialize_for(binding, body_of=lambda locator: b'FULL', include_session=False)
        self.assertIsNone(err)
        self.assertEqual(stable, b'COMPOSE-CACHED')
if __name__ == '__main__':
    unittest.main(verbosity=2)
