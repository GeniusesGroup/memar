#!/usr/bin/env python3
# For license and copyright information please see the LEGAL file in the code repository
from __future__ import annotations
import re
from importlib import import_module
from pathlib import Path
from types import ModuleType
from typing import Any
PROVIDER_MODULES = 'modules-plugable.computer.memory'
BIND = 'bind'
BUNDLE_MEDIA = {
    'memar-git': 'bundles.memar_adaptor.git.git',
    'files': 'bundles.memar_adaptor.fs.services.store_adapter.filesystem',
    'filesystem': 'bundles.memar_adaptor.fs.services.store_adapter.filesystem',
}
_m_errors = import_module('bundles.memar.services.memory.errors.errors')
OpeningRefusal = _m_errors.OpeningRefusal
OpenRefused = _m_errors.OpenRefused
CAPABILITY_NAME = re.compile('[a-z0-9]+(?:-[a-z0-9]+)*')

def adapter_module(name: str) -> ModuleType | None:
    if not CAPABILITY_NAME.fullmatch(name):
        return None
    try:
        module = import_module(BUNDLE_MEDIA.get(name) or f'{PROVIDER_MODULES}.{name}.{name}')
    except ImportError:
        return None
    return module if callable(getattr(module, BIND, None)) else None

def _bind(module: ModuleType, project: Path, class_name: str) -> Any:
    try:
        return module.bind(project, class_name)
    except getattr(module, 'BindingError', ()) as error:
        return OpenRefused(OpeningRefusal.MALFORMED, f'the class `{class_name}` cannot be bound: {error}')


def _shares(module: ModuleType, project: Path, other: str, adapter: Any) -> bool:
    peer = _bind(module, project, other)
    return not isinstance(peer, OpenRefused) and adapter.same_binding(peer)


def _select_adapter(project: Path, class_name: str) -> Any:
    preferences = import_module('modules.computer.software.edges.manifest.services.preferences')
    where = preferences.preferences_path(project)
    bindings = preferences.memory_preference(project)
    if bindings is None:
        return OpenRefused(OpeningRefusal.MALFORMED, f'`{preferences.MEMORY_KEY}` in {where} is not `class=adapter` pairs separated by commas, each class once, so `{class_name}` cannot be opened')
    if class_name not in bindings:
        line = preferences.memory_binding_text({**bindings, class_name: '<adapter>'})
        return OpenRefused(OpeningRefusal.NOT_BOUND, f'the class `{class_name}` is bound to no adapter: put `{preferences.MEMORY_KEY}: {line}` in the `{preferences.BLOCK_KEY}:` block of {where}')
    name = bindings[class_name]
    module = adapter_module(name)
    if module is None:
        return OpenRefused(OpeningRefusal.MALFORMED, f'the class `{class_name}` is bound to `{name}` in {where}, and no module at {PROVIDER_MODULES} of that name offers `{BIND}`')
    adapter = _bind(module, project, class_name)
    if isinstance(adapter, OpenRefused):
        return adapter
    others = sorted(
        other for other, bound in bindings.items()
        if other != class_name and adapter_module(bound) is module and _shares(module, project, other, adapter)
    )
    if others:
        return OpenRefused(OpeningRefusal.SHARED_BINDING, f'the class `{class_name}` and {", ".join((f"`{other}`" for other in others))} are bound to the same authority of `{name}` in {where}')
    return adapter

def open(project: Path, class_name: str, needs: Any) -> Any:
    adapter = _select_adapter(project, class_name)
    if isinstance(adapter, OpenRefused):
        return adapter
    return adapter.open_record(needs)


def open_graph(project: Path, needs: Any, identifier: Any=None, runtime_bindings: Any=None) -> Any:
    if (identifier is None) != (runtime_bindings is None):
        return OpenRefused(OpeningRefusal.NOT_BOUND, 'an explicit Graph identifier and Graph_Runtime_Bindings must be supplied together')
    if identifier is not None and (type(identifier) is not bytes or len(identifier) != 16):
        return OpenRefused(OpeningRefusal.MALFORMED, 'the Graph identifier must be 16 bytes')
    layout = None
    if identifier is None:
        graph = import_module('modules-plugable.math.graph.graph')
        preferences = import_module('modules.computer.software.edges.manifest.services.preferences')
        layout, detail = graph.layout_of(project)
        if layout is None:
            return OpenRefused(OpeningRefusal.MALFORMED, f'{detail} in {preferences.preferences_path(project)}, so `graph` cannot be opened')
    adapter = _select_adapter(project, 'graph')
    if isinstance(adapter, OpenRefused):
        return adapter
    if identifier is None:
        return adapter.open_legacy_graph(needs, layout)
    return adapter.open_graph(needs, identifier, runtime_bindings, None)


class _Graph_Invocation_Runtime:
    def __init__(self, opener, default_identifier=None, legacy_opener=None) -> None:
        self._opener = opener
        self._default_identifier = default_identifier
        self._legacy_opener = legacy_opener

    def AcquireGraph(self, selection):
        identifier, given = selection.Get__Graph_Identifier_Selection()
        selected = identifier if given else self._default_identifier
        if selected is None:
            if self._legacy_opener is None:
                raise RuntimeError('no Graph is bound to this invocation')
            graph = self._legacy_opener()
        else:
            graph = self._opener(selected)
        if isinstance(graph, OpenRefused):
            raise RuntimeError(f'Memory could not bind the invocation Graph: {graph.detail}')
        if selected is not None and graph.GetGraphIdentifier() != selected:
            graph.close()
            raise RuntimeError('the selected Graph differs from the invocation binding')
        return graph

    def ReleaseGraph(self, graph):
        graph.close()
        return None


def graph_invocation_runtime(project: Path, needs: Any=None, runtime_bindings: Any=None, default_identifier: Any=None):
    if needs is None:
        needs = import_module('modules-plugable.computer.memory.record.record').Needs()
    return _Graph_Invocation_Runtime(
        lambda identifier: open_graph(project, needs, identifier, runtime_bindings),
        default_identifier,
    )


def legacy_graph_invocation_runtime(project: Path, needs: Any=None):
    """Bind historical relation-side callers to their configured legacy Graph."""
    if needs is None:
        needs = import_module('modules-plugable.computer.memory.record.record').Needs()

    def no_core_graph(identifier):
        raise RuntimeError('this legacy invocation has no core Graph runtime bindings')

    return _Graph_Invocation_Runtime(
        no_core_graph, legacy_opener=lambda: open_graph(project, needs),
    )
