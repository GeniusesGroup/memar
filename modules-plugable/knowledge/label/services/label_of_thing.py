#!/usr/bin/env python3
# For license and copyright information please see the LEGAL file in the code repository
"""label_of_thing.py — a label put on a thing, through the base label service; the widget of the Label module."""
from __future__ import annotations
from importlib import import_module
from typing import Any

SERVICE_ATTACH_LABEL = import_module('modules-plugable.knowledge.label.services.attach-label-service.attach_label_service').SERVICE_IDENTIFIER
_task_identifier = import_module('modules-plugable.management.task.services.task_identifier')
declare = import_module('modules.process.service.primitive.declaration').declare


def _thing_identifier(thing: str) -> str:
    return _task_identifier.resolve_spelling(str(thing))


def attach_label(thing: str, word: str, project: Any = None, services=None) -> None:
    registry = services if services is not None else import_module('modules.process.service.composition').process_services()
    registry.get_by_id(SERVICE_ATTACH_LABEL).Invoke(thing=_thing_identifier(thing), word=str(word), project=project)


DECLARATIONS = (
    declare(
        attach_label,
        name='attach',
        summary='put a label on a thing',
        description='Put a label word on a thing; the thing keeps its other labels.',
        takes=('thing', 'word', 'project'),
        help={'thing': 'the thing, by identity or by name', 'word': 'the label word'},
    ),
)
