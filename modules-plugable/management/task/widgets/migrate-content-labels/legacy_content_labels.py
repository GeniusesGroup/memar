#!/usr/bin/env python3
# For license and copyright information please see the LEGAL file in the code repository
"""Migration-only decoder for Label metadata in old Task Content front matter."""
from __future__ import annotations
import csv
from importlib import import_module
from modules.knowledge.label.primitive.declared_label import DeclaredLabel
from modules.knowledge.label.primitive.label import Label, LabelProblem

LABEL_FIELDS = frozenset({'labels', 'topic', 'kind', 'act'})


def clean_legacy_fields(text: str) -> str:
    """Remove only legacy Label fields from front matter; retain all other bytes of the text."""
    plan_text = import_module('modules-plugable.knowledge.documentation.plan.services.plan_text')
    lines = text.splitlines(keepends=True)
    _, body_start = plan_text.front_matter([line.rstrip('\r\n') for line in lines])
    if not body_start:
        return text
    kept = []
    dropping = False
    for line in lines[1:body_start - 1]:
        if line[:1] not in (' ', '\t'):
            key = line.split(':', 1)[0].strip().casefold() if ':' in line else ''
            dropping = key in LABEL_FIELDS
        if not dropping:
            kept.append(line)
    return ''.join((lines[0], *kept, *lines[body_start - 1:]))



def _declared(text: str) -> Label | None:
    wanted = text.strip().casefold()
    return next((member.as_label for member in DeclaredLabel.all_declared()
                 if wanted in (member.title.casefold(), member.id.casefold())), None)


def _written_values(raw: str) -> tuple[str, ...]:
    """Read block-list items or scalar/flow values separated by YAML commas."""
    values = []
    for line in raw.splitlines():
        line = line.strip()
        if not line:
            continue
        if line.startswith('[') and line.endswith(']'):
            line = line[1:-1]
        try:
            row = next(csv.reader([line], skipinitialspace=True, strict=True))
        except (csv.Error, StopIteration) as error:
            raise LabelProblem(f'legacy Label field {raw!r} is ambiguous') from error
        values.extend(value.strip() for value in row if value.strip())
    return tuple(values)


def labels_from_text(text: str) -> tuple[Label, ...]:
    """Return exact Label identities named by old label fields; never guess or mint."""
    plan_text = import_module('modules-plugable.knowledge.documentation.plan.services.plan_text')
    front, _ = plan_text.front_matter(text.splitlines())
    if not front:
        return ()
    found: list[Label] = []
    for key, raw in front.items():
        if key.strip().casefold() not in LABEL_FIELDS:
            continue
        for written in _written_values(raw):
            label = Label.read(written)
            if label is not None:
                label = _declared(label.id) or _declared(label.title)
            elif written.endswith(')') and '(' in written:
                title, _, identifier = written[:-1].rpartition('(')
                label = _declared(identifier) or _declared(title)
            if label is None:
                kind, separator, title = written.partition('=')
                if separator:
                    kind_label = DeclaredLabel.read_among(DeclaredLabel.all_declared(), kind)
                    members = DeclaredLabel.having(kind_label) if kind_label is not None else ()
                    label = DeclaredLabel.read_among(members, title)
                else:
                    label = _declared(written)
            if label is None:
                raise LabelProblem(f'legacy label {written!r} is not an exact declared Label; declare it before migration')
            if label not in found:
                found.append(label)
    return tuple(found)
