#!/usr/bin/env python3
# For license and copyright information please see the LEGAL file in the code repository
from __future__ import annotations
from importlib import import_module
from pathlib import Path
from typing import Callable
from modules.knowledge.content.primitive import topic
PlanKey = import_module('modules-plugable.knowledge.documentation.plan.primitive.plan_key').PlanKey
KINDS = (topic.LABEL_KIND,)
TOPIC = topic.LABEL_KIND_NAME

def kinds_listing() -> str:
    return ', '.join((kind.name for kind in KINDS))

def project_of(front: dict[str, str] | None) -> Path | None:
    named = (front or {}).get(PlanKey.PROJECT.key, '').strip()
    return Path(named) if named else None

def registry_of(front: dict[str, str] | None, registry_for: Callable[[Path | None], LabelRegistry]) -> LabelRegistry:
    return registry_for(project_of(front))


