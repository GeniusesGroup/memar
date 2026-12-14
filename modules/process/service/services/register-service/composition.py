#!/usr/bin/env python3
# For license and copyright information please see the LEGAL file in the code repository
from __future__ import annotations
from importlib import import_module

Registry = import_module('modules.process.service.primitive.registry').Registry

_REGISTRY: Registry | None = None
_READY = False


def process_services(graph_opener=None) -> Registry:
    """Return the process-wide service registry (lazy, with defaults once)."""
    global _REGISTRY, _READY
    if _REGISTRY is None:
        _REGISTRY = Registry()
    if not _READY:
        register_defaults(_REGISTRY, graph_opener)
        _READY = True
    elif graph_opener is not None:
        raise RuntimeError('Graph opener must be bound before the process service registry is initialized')
    return _REGISTRY


def register_defaults(services: Registry, graph_opener=None) -> None:
    import_module('modules.math.type.services.register_services').register_services(services, graph_opener)
    import_module('modules-plugable.identity.thing.priority.services.register_services').register_services(services)
    import_module('modules-plugable.knowledge.label.status.services.register_services').register_services(services)
    import_module('modules-plugable.knowledge.label.services.register_services').register_services(services)
    import_module('modules-plugable.management.task.widgets.migrate_status.migrate_status').register_services(services)


def reset_for_tests() -> None:
    global _REGISTRY, _READY
    _REGISTRY = None
    _READY = False
