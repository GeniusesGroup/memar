#!/usr/bin/env python3
# For license and copyright information please see the LEGAL file in the code repository
from __future__ import annotations
from machine.console import fail
from modules.knowledge.label.primitive.declared_label import DeclaredLabel
from modules.knowledge.label.primitive.label import Labels
from modules.knowledge.label.primitive.label_store import LabelStore

SERVICE_SET = 'a8f521cf-d7dd-5c98-b24c-ca907a12da4b'
SERVICE_UUID = SERVICE_SET


def set_status(store: LabelStore, thing: object, word: str, allowed: tuple[type, ...], only_from: tuple[str, ...] | None = None) -> None:
    pool = tuple(allowed)
    pool_text = DeclaredLabel.listing_of(pool)
    member = DeclaredLabel.read_among(pool, str(word))
    if member is None:
        fail(f'a status word of {thing} is one of {pool_text}; {word!r} is not one')
    wanted = member.as_label
    pool_ids = {held.as_label.id for held in pool}
    from_ids = None
    if only_from is not None:
        sources = [DeclaredLabel.read_among(pool, str(source)) for source in only_from]
        if any(source is None for source in sources):
            fail(f'a status word to change from is one of {pool_text}; got {", ".join(str(source) for source in only_from)}')
        from_ids = {source.as_label.id for source in sources}

    def make(held: Labels) -> Labels | None:
        if from_ids is not None and not any(item.id in from_ids for item in held):
            fail(f'{thing} holds none of the statuses it may change from, so it is not given {member.title}')
        items = []
        placed = False
        for item in held:
            if item.id in pool_ids:
                if not placed:
                    items.append(wanted)
                    placed = True
            elif item.id != wanted.id:
                items.append(item)
        if not placed:
            items.append(wanted)
        next_labels = Labels(tuple(items))
        return None if next_labels == held else next_labels

    store.edit(thing, make)
