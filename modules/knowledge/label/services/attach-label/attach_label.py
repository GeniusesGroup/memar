#!/usr/bin/env python3
# For license and copyright information please see the LEGAL file in the code repository
from __future__ import annotations
from modules.knowledge.label.primitive.label import Label, Labels
from modules.knowledge.label.primitive.label_store import LabelStore

def attach(store: LabelStore, thing: object, label: Label) -> None:
    def make(held: Labels) -> Labels | None:
        return None if any(item.id == label.id for item in held) else held.with_label(label)
    store.edit(thing, make)
