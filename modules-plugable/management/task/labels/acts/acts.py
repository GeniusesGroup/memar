#!/usr/bin/env python3
# For license and copyright information please see the LEGAL file in the code repository
from __future__ import annotations
from importlib import import_module
from modules.knowledge.label.primitive.declared_label import DeclaredLabel
Label_Act = import_module('modules-plugable.management.task.labels.acts.Act').Label_Act


class _ActCatalog(type):
    """Compatibility query over Act Label declarations; it owns no Act roster."""

    def __getattr__(cls, name: str):
        found = DeclaredLabel.read_among(cls.all(), name)
        if found is None:
            raise AttributeError(name)
        return found


class Acts(metaclass=_ActCatalog):
    """Compatibility lookup over the Agency Act Label declarations."""

    @classmethod
    def all(cls) -> tuple[type, ...]:
        DeclaredLabel.ensure_under('modules-plugable.management.task.labels.acts')
        return DeclaredLabel.having(Label_Act)

    @classmethod
    def read(cls, text: str):
        return DeclaredLabel.read_among(cls.all(), text)

    @classmethod
    def titles(cls) -> tuple[str, ...]:
        return tuple(act.title for act in cls.all())
