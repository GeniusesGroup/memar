#!/usr/bin/env python3
# For license and copyright information please see the LEGAL file in the code repository
from __future__ import annotations
from collections.abc import Callable
from importlib import import_module
_m_entity = import_module('modules.knowledge.content.primitive.addressable_entity')
AddressableEntity = _m_entity.AddressableEntity
_m_comp = import_module('modules-plugable.mind.attention.protocol.composition')
LAYER_STABLE = _m_comp.LAYER_STABLE
LAYER_SESSION = _m_comp.LAYER_SESSION
LAYER_EVENT = _m_comp.LAYER_EVENT
TakeupBinding = _m_comp.TakeupBinding
_m_resolve = import_module('modules-plugable.mind.attention.services.resolve_composition')
ResolveComposition = _m_resolve.ResolveComposition

class SerializeForIntelligence:

    def __init__(self, resolve: ResolveComposition | None=None, body_of: Callable[[AddressableEntity], bytes] | None=None, prefix_cache=None, durable_kv=None) -> None:
        self.resolve = resolve or ResolveComposition()
        self.body_of = body_of or (lambda locator: b'')
        self.prefix_cache = prefix_cache
        self.durable_kv = durable_kv
        self.light_model = None

    def serialize(self, binding: TakeupBinding, include_session: bool=False) -> tuple[bytes, bytes, bytes, str | None]:
        version = binding.version
        cached = self._stable_from_adapters(version)
        if cached is not None:
            stable, err = cached
            if err is not None:
                return (b'', b'', b'', err)
            session, event, err = self._session_and_event(binding, include_session)
            if err is not None:
                return (b'', b'', b'', err)
            return (stable, session, event, None)
        composition, err = self.resolve.resolve(version)
        if err or composition is None:
            return (b'', b'', b'', err or 'composition version unknown')
        stable = bytearray()
        session = bytearray()
        for entry in composition.entries:
            body = self.body_of(entry.locator)
            if entry.layer == LAYER_STABLE:
                stable.extend(body)
            elif entry.layer == LAYER_SESSION and include_session:
                session.extend(body)
        event = b''
        if binding.event_present and binding.event is not None:
            event = self.body_of(binding.event)
        stable_bytes = bytes(stable)
        self._remember_stable(version, stable_bytes)
        return (stable_bytes, bytes(session), event, None)

    def _stable_from_adapters(self, version) -> tuple[bytes, str | None] | None:
        if self.prefix_cache is not None:
            prefix, found, err = self.prefix_cache.get_prefix(version)
            if err is not None:
                return (b'', err)
            if found:
                return (prefix, None)
        if self.durable_kv is not None:
            value, found, err = self.durable_kv.get_bytes(version)
            if err is not None:
                return (b'', err)
            if found:
                return (value, None)
        return None

    def _remember_stable(self, version, stable: bytes) -> None:
        if self.prefix_cache is not None:
            self.prefix_cache.put_prefix(version, stable)
        if self.durable_kv is not None:
            self.durable_kv.put_bytes(version, stable)

    def _session_and_event(self, binding: TakeupBinding, include_session: bool) -> tuple[bytes, bytes, str | None]:
        if not include_session and not (binding.event_present and binding.event is not None):
            return (b'', b'', None)
        composition, err = self.resolve.resolve(binding.version)
        if err or composition is None:
            return (b'', b'', err or 'composition version unknown')
        session = bytearray()
        if include_session:
            for entry in composition.entries:
                if entry.layer == LAYER_SESSION:
                    session.extend(self.body_of(entry.locator))
        event = b''
        if binding.event_present and binding.event is not None:
            event = self.body_of(binding.event)
        return (bytes(session), event, None)
