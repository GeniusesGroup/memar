#!/usr/bin/env python3
# For license and copyright information please see the LEGAL file in the code repository
from __future__ import annotations
from modules.knowledge.label.primitive.label import Label, Labels
from modules.knowledge.label.primitive.label_store import LabelStore

def detach(store: LabelStore, thing: object, label: Label) -> None:
    def make(held: Labels) -> Labels | None:
        return held.without(label) if any(item.id == label.id for item in held) else None
    store.edit(thing, make)
