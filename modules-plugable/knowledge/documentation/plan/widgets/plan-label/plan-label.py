#!/usr/bin/env python3
# For license and copyright information please see the LEGAL file in the code repository
from __future__ import annotations
from importlib import import_module
from pathlib import Path
from modules.knowledge.label.primitive.label import FLAG_SEPARATOR, Label
_m_plan_registry = import_module('modules-plugable.knowledge.documentation.plan.services.plan-registry.plan_registry')
_m_resolve = import_module('modules.knowledge.label.widgets.resolve-label.resolve_label')
distance = import_module('modules.knowledge.text.services.text-distance.text_distance').distance

def checked_label(text: str, held: _m_plan_registry.PlanRegistry, project: Path | None) -> Label:
    return _m_resolve.checked(held.registry, text, distance, held.declarations, project)

