#!/usr/bin/env python3
# For license and copyright information please see the LEGAL file in the code repository
from __future__ import annotations
from dataclasses import dataclass
from importlib import import_module
from pathlib import Path
from modules.knowledge.label.primitive.label import LabelRegistry
from modules.knowledge.label.services.declarations import Declared, declared
_m_plan_front = import_module('modules-plugable.knowledge.documentation.plan.services.plan-front.plan_front')

@dataclass(frozen=True)
class PlanRegistry:
    registry: LabelRegistry
    declarations: tuple[Declared, ...]

def read(project: Path | None) -> PlanRegistry:
    found = declared(project) if project is not None and project.is_dir() else ()
    # Acts are Label-domain values attached to Content identifiers through Conversation.
    return PlanRegistry(LabelRegistry(_m_plan_front.KINDS, (item.definition for item in found)), found)

def registry_of(front: dict[str, str] | None) -> LabelRegistry:
    return _m_plan_front.registry_of(front, lambda project: read(project).registry)
