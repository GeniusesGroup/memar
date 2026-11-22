#!/usr/bin/env python3
# For license and copyright information please see the LEGAL file in the code repository
from __future__ import annotations
from modules.knowledge.label.primitive.label_store import LabelStore

SERVICE_READ = 'a5dff5eb-64bc-5d5c-980d-e83b10ebacb7'
SERVICE_UUID = SERVICE_READ


def read_status(store: LabelStore, thing: object, allowed: tuple[type, ...]) -> tuple[type | None, bool]:
    by_id = {held.as_label.id: held for held in allowed}
    for item in store.get(thing):
        found = by_id.get(item.id)
        if found is not None:
            return found, True
    return None, False
