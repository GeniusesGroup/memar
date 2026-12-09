#!/usr/bin/env python3
# For license and copyright information please see the LEGAL file in the code repository
from __future__ import annotations
from importlib import import_module
from pathlib import Path
_m_entity = import_module('modules.knowledge.content.primitive.addressable_entity')
AddressableEntity = _m_entity.AddressableEntity
PathLocatorRefused = _m_entity.PathLocatorRefused
_m_comp = import_module('modules-plugable.mind.attention.protocol.composition')
CompositionStore = _m_comp.CompositionStore
CompositionVersion = _m_comp.CompositionVersion
TakeupBinding = _m_comp.TakeupBinding
DEFAULT_STORE = _m_comp.DEFAULT_STORE
_m_resolve = import_module('modules-plugable.mind.attention.services.resolve_composition')
ResolveComposition = _m_resolve.ResolveComposition

class BindTakeup:

    def __init__(self, store: CompositionStore | None=None, resolve: ResolveComposition | None=None) -> None:
        self.store = store or DEFAULT_STORE
        self.resolve = resolve or ResolveComposition(self.store)

    def bind(self, principal: str, version: CompositionVersion, event: AddressableEntity | None, event_present: bool) -> tuple[TakeupBinding | None, str | None]:
        if event_present:
            if isinstance(event, Path) or (event is not None and (not isinstance(event, AddressableEntity))):
                raise PathLocatorRefused('a filesystem Path does not conform as Addressable_Entity')
        if not self.store.known(version):
            return (None, 'composition version unknown or invalidated; Bind refuses')
        found, err = self.resolve.resolve(version)
        if err or found is None:
            return (None, err or 'composition version unknown or invalidated; Bind refuses')
        binding = TakeupBinding(principal, version, event if event_present else None, event_present)
        self.store.remember_binding(binding)
        return (binding, None)
