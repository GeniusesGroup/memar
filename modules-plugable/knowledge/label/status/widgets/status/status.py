#!/usr/bin/env python3
# For license and copyright information please see the LEGAL file in the code repository
from __future__ import annotations
from importlib import import_module
from modules.knowledge.label.primitive.declared_label import DeclaredLabel
from modules.knowledge.label.primitive.label_store import LabelStore

set_status = import_module('modules-plugable.knowledge.label.status.services.set-status.set_status').set_status
read_status = import_module('modules-plugable.knowledge.label.status.services.read-status.read_status').read_status


def _said(word: type | None) -> str:
    return word.key if word is not None else '(none)'


def status(store: LabelStore, thing: object, allowed: tuple[type, ...], word: str | None = None, only_from: tuple[str, ...] | None = None) -> str:
    was, _ = read_status(store, thing, allowed)
    if word is not None:
        set_status(store, thing, word, allowed, only_from)
    now, _ = read_status(store, thing, allowed)
    line = f'{thing}  status {_said(now)}, was {_said(was)}'
    if word is None:
        return f'{line}\nallowed: {DeclaredLabel.listing_of(tuple(allowed))}'
    return line
