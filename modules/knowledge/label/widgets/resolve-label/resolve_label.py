#!/usr/bin/env python3
# For license and copyright information please see the LEGAL file in the code repository
from __future__ import annotations
from importlib import import_module
from pathlib import Path
from typing import Callable, Iterable
from machine.console import fail
from modules.knowledge.label.primitive.label import FLAG_SEPARATOR, Label, LabelProblem, LabelRegistry, Labels
from modules.knowledge.label.services.declarations import FOLDER, NAME, Declared
nearest = import_module('modules.knowledge.label.services.nearest-labels.nearest_labels').nearest

def _class_name(word: str) -> str:
    return ''.join(part[:1].upper() + part[1:] for part in word.replace('-', '_').split('_'))

def _declaring_files(registry: LabelRegistry, kind: str, declarations: Iterable[Declared], root: Path | None) -> list[str]:
    wanted = registry.kinds[kind].label
    return sorted({str(item.source.relative_to(root)) if root else str(item.source) for item in declarations if item.definition.is_a(wanted)})

def _undeclared(registry: LabelRegistry, kind: str, word: str, label: Label, distance: Callable[[str, str], int], declarations: Iterable[Declared], root: Path | None) -> str:
    said = f"{kind} {word!r} is declared by no module of this project; a {kind} is declared by the domain whose subject it is. Write class `{NAME}{_class_name(word)}(DeclaredLabel)` in that module's `{FOLDER}/` folder with id={label.id!r} and labels=(Label_{kind},), then attach the label"
    files = _declaring_files(registry, kind, declarations, root)
    if files:
        said += f"; this project declares its {kind} labels in {', '.join(files)}"
    near = [item.title for item in nearest(registry, kind, word, distance)]
    if near:
        said += f"; near it: {', '.join(near)} — if it is one of them, use that one"
    return said

def checked(registry: LabelRegistry, text: str, distance: Callable[[str, str], int], declarations: Iterable[Declared]=(), root: Path | None=None, *, accepted: Labels | None=None) -> Label:
    try:
        label, fresh = registry.resolve(text)
    except LabelProblem as problem:
        fail(str(problem))
    kind = text.partition(FLAG_SEPARATOR)[0].strip()
    if fresh is not None:
        fail(_undeclared(registry, kind, fresh.label.title, fresh.label, distance, declarations, root))
    if accepted is not None:
        allowed = {item.id for item in accepted}
        if label.id not in allowed and not any(item.id in allowed for item in registry.labels_of(label)):
            titles = ', '.join(item.title for item in accepted) or '(none)'
            fail(f'this content does not accept {label.title}; it accepts {titles}')
    return label

def to_remove(registry: LabelRegistry, text: str, carried: Labels) -> Label | None:
    try:
        label, fresh = registry.resolve(text)
    except LabelProblem as problem:
        fail(str(problem))
    if fresh is None:
        return label
    return next((item for item in carried if item.title == fresh.label.title), None)
