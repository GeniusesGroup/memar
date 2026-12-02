#!/usr/bin/env python3
# For license and copyright information please see the LEGAL file in the code repository
from __future__ import annotations
import re
from importlib import import_module
from pathlib import Path
from types import ModuleType
from typing import Any
STORE_CAPSULES = 'modules-plugable.computer.memory'
BIND = 'bind'
BUNDLE_MEDIA = {
    'memar-git': 'bundles.memar_adaptor.git.git',
    'files': 'bundles.memar_adaptor.fs.services.store_adapter.filesystem',
    'filesystem': 'bundles.memar_adaptor.fs.services.store_adapter.filesystem',
}
_m_errors = import_module('bundles.memar.services.memory.errors.errors')
_m_store_errors = import_module('modules.computer.memory.store.errors.errors')
OpeningRefusal = _m_errors.OpeningRefusal
OpenRefused = _m_errors.OpenRefused
CAPABILITY_NAME = re.compile('[a-z0-9]+(?:-[a-z0-9]+)*')

def adapter_module(name: str) -> ModuleType | None:
    if not CAPABILITY_NAME.fullmatch(name):
        return None
    try:
        module = import_module(BUNDLE_MEDIA.get(name) or f'{STORE_CAPSULES}.{name}.{name}')
    except ImportError:
        return None
    return module if callable(getattr(module, BIND, None)) else None

def _close(store: Any) -> None:
    close = getattr(store, 'close', None)
    if callable(close):
        close()

def _shares(module: ModuleType, project: Path, other: str, adapter: Any) -> bool:
    try:
        return module.bind(project, other).store == adapter.store
    except _m_store_errors.Raised:
        return False

def _bound_store(project: Path, class_name: str, needs: Any, layable: Any) -> Any:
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
        return OpenRefused(OpeningRefusal.MALFORMED, f'the class `{class_name}` is bound to `{name}` in {where}, and no module at {STORE_CAPSULES} of that name offers `{BIND}`')
    adapter = module.bind(project, class_name)
    others = sorted((other for other, bound in bindings.items() if other != class_name and bound == name and _shares(module, project, other, adapter)))
    if others:
        return OpenRefused(OpeningRefusal.SHARED_STORE, f'the class `{class_name}` and {", ".join((f"`{other}`" for other in others))} are bound to one store of `{name}` in {where}')
    store = adapter.open()
    if not layable(store):
        _close(store)
        return OpenRefused(OpeningRefusal.LESS_THAN_NEEDED, f'the class `{class_name}` is bound to `{name}`, whose store is not a sparse store of any address and value length')
    unmet = needs.unmet(store)
    if unmet:
        _close(store)
        return OpenRefused(OpeningRefusal.LESS_THAN_NEEDED, f'the class `{class_name}` needs of `{name}` ' + '; '.join(unmet))
    catalog = import_module('modules.computer.memory.store.catalog')
    try:
        return catalog.Store_Catalog(store)
    except catalog.CatalogError as error:
        _close(store)
        return OpenRefused(OpeningRefusal.LESS_THAN_NEEDED, f'the class `{class_name}` needs a Store with stable identity metadata: {error}')

def open(project: Path, class_name: str, needs: Any) -> Any:
    record = import_module(f'{STORE_CAPSULES}.record.record')
    store = _bound_store(project, class_name, needs, record.layable)
    return store if isinstance(store, OpenRefused) else record.Record(store)

def open_graph(project: Path, needs: Any, identifier: Any=None, runtime_bindings: Any=None) -> Any:
    class_name = 'graph'
    layout = None
    if identifier is None:
        graph = import_module('modules-plugable.math.graph.graph')
        graph_layable = graph.layable
        preferences = import_module('modules.computer.software.edges.manifest.services.preferences')
    else:
        graph = import_module('modules.math.graph.graph')
        graph_layable = graph.layable
    if identifier is not None and runtime_bindings is None:
        return OpenRefused(OpeningRefusal.NOT_BOUND, 'Graph_Runtime_Bindings are not configured in Memory composition')
    if identifier is None:
        layout, detail = graph.layout_of(project)
        if layout is None:
            return OpenRefused(OpeningRefusal.MALFORMED, f'{detail} in {preferences.preferences_path(project)}, so `{class_name}` cannot be opened')
    store = _bound_store(project, class_name, needs, graph_layable)
    if isinstance(store, OpenRefused):
        return store
    if identifier is not None:
        catalog = import_module('modules.computer.memory.store.catalog')
        try:
            opened_graph = graph.Graph_Store(store, identifier, runtime_bindings)
        except graph.Graph_Error as error:
            _close(store)
            return OpenRefused(OpeningRefusal.LESS_THAN_NEEDED, f'the bound Store cannot open the core Graph: {error}')
        try:
            store.register_graph(identifier)
        except catalog.CatalogError as error:
            opened_graph.close()
            reason = OpeningRefusal.MALFORMED if isinstance(error, catalog.CatalogMalformed) else OpeningRefusal.LESS_THAN_NEEDED
            return OpenRefused(reason, f'the Graph identifier cannot be registered in its Store catalog: {error}')
        return opened_graph
    return graph.Graph_Store(store, layout, None)
