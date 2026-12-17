#!/usr/bin/env python3
# For license and copyright information please see the LEGAL file in the code repository
from __future__ import annotations
from dataclasses import dataclass
from importlib import import_module

_registry_module = import_module('modules.process.service.services.register-service.registry')
Registry = _registry_module.Registry


@dataclass(frozen=True)
class Service_Registration_Scope:
    """One consumer's registry and registration capability."""

    registry: Registry
    registrar: object


def new_service_scope() -> Service_Registration_Scope:
    """Create a registry isolated to one consumer's bindings."""
    registry = Registry()
    return Service_Registration_Scope(
        registry=registry,
        registrar=_registry_module._Registration_View(registry),
    )


_REGISTRY: Registry | None = None
_READY = False


def process_services() -> Registry:
    """Return the process-wide service registry (lazy, with defaults once)."""
    global _REGISTRY, _READY
    if _REGISTRY is None:
        _REGISTRY = Registry()
    if not _READY:
        register_defaults(_REGISTRY)
        _READY = True
    return _REGISTRY


def register_defaults(services: Registry) -> None:
    from modules.process.service.invocation import service_scheduler
    observations = import_module("modules.process.scheduler.services.observations")
    observations.register_services(services, service_scheduler(), observations.authorize_observation)
    import_module('modules.math.type.services.register_services').register_services(services)
    import_module('modules-plugable.process.rule.register_services').register_services(services)
    import_module('modules-plugable.identity.thing.priority.services.register_services').register_services(services)
    import_module('modules-plugable.knowledge.label.status.services.register_services').register_services(services)
    import_module('modules-plugable.knowledge.label.services.register_services').register_services(services)
    import_module('modules-plugable.management.task.widgets.migrate_status.migrate_status').register_services(services)


def reset_for_tests() -> None:
    global _REGISTRY, _READY
    _REGISTRY = None
    _READY = False
