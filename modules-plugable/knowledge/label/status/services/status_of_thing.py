#!/usr/bin/env python3
# For license and copyright information please see the LEGAL file in the code repository
"""status_of_thing.py — the Status of a thing, set through the base label service; the widget of the Status module.

The widget belongs to the module whose subject it is (Status), not to the kind of thing that carries one: a task, a
document or any other thing is named to it and the widget asks the base service to put the Status word on that node.
A widget that gathers acts of several modules (a task's title, summary and Status together) is a page, and the page
introduces it. The file sits in `services/` until the router finds declarations without importing every widget.
"""
from __future__ import annotations
from importlib import import_module
from typing import Any

SERVICE_SET_STATUS = import_module('modules-plugable.knowledge.label.status.services.set-status.set_status').SERVICE_SET
_task_identifier = import_module('modules-plugable.management.task.services.task_identifier')
declare = import_module('modules.process.service.primitive.declaration').declare


def _thing_identifier(thing: str) -> str:
    return _task_identifier.resolve_spelling(str(thing))


def set_status(thing: str, word: str, project: Any = None, only_from: tuple[str, ...] | None = None, services=None) -> None:
    registry = services if services is not None else import_module('modules.process.service.composition').process_services()
    arguments = {'thing': _thing_identifier(thing), 'word': word, 'project': project}
    if only_from is not None:
        arguments['only_from'] = only_from
    registry.get_by_id(SERVICE_SET_STATUS).Invoke(**arguments)


DECLARATIONS = (
    declare(
        set_status,
        name='set',
        summary="set the Status of a thing",
        description="Set the Status of a thing to one of the Status words (Queued, Active, Blocked, Complete, ...). The thing is named by its identity or by the name that identity derives from (a task's id). Only the Status label changes; the thing's other labels stay.",
        takes=('thing', 'word', 'project', 'only_from'),
        help={'thing': 'the thing, by identity or by name', 'word': 'the Status word', 'only_from': 'Status words the thing must hold now for the change to apply'},
    ),
)
