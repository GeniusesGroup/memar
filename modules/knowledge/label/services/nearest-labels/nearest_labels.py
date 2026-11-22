#!/usr/bin/env python3
# For license and copyright information please see the LEGAL file in the code repository
from __future__ import annotations
from typing import Callable
from modules.knowledge.label.primitive.declared_label import DeclaredLabel
from modules.knowledge.label.primitive.label import Labels, LabelRegistry
NEAR_EDITS = 2

def nearest(registry: LabelRegistry, kind: str, title: str, distance: Callable[[str, str], int], edits: int=NEAR_EDITS) -> Labels:
    near = []
    for definition in registry.definitions(kind):
        declaration = DeclaredLabel.of(definition.label)
        if declaration is not None and declaration.ExpiryDate():
            continue
        if distance(title, definition.label.title) <= edits:
            near.append(definition.label)
    return Labels(tuple(sorted(near, key=lambda label: label.title)))
