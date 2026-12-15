#!/usr/bin/env python3
# For license and copyright information please see the LEGAL file in the code repository
from __future__ import annotations
from importlib import import_module
from pathlib import Path
from modules.knowledge.content.labels.Topic import Label_Topic

TASK_TYPE_IDENTIFIER = '20261126-T173000.934904167Z-B84C8B29237BDE0F'


def classify(identifier: str, project: Path, *, wiring=None, services=None) -> None:
    """Type a Task and declare only its Topic and Status Label policy."""
    del wiring  # Graph opening and Type_Is ownership belong to Computer Type/Memory.
    if services is None:
        services = import_module('modules.process.service.composition').process_services()
    allow_module = import_module('modules-plugable.knowledge.label.services.allow-label.allow-label')
    allow_service = services.get_by_id(allow_module.SERVICE_IDENTIFIER)
    if allow_service is None:
        raise RuntimeError('the Label domain Allow Label service is not registered')
    status_kind = import_module('modules-plugable.knowledge.label.status.labels.Status').Label_Status
    for kind in (Label_Topic, status_kind):
        allow_service.Invoke(thing=TASK_TYPE_IDENTIFIER, word=kind.id, project=project)
    type_edges = import_module('modules.math.type.services.put-type-is.put_type_is')
    type_service = services.get_by_id(type_edges.SERVICE_IDENTIFIER)
    if type_service is None:
        raise RuntimeError('the registered Type Put Type_Is service is missing')
    response, error = type_service.Invoke(type_edges.Put_Type_Is_Request(
        identifier, TASK_TYPE_IDENTIFIER, Path(project),
    ))
    if error is not None:
        raise RuntimeError(f'Type Put Type_Is refused Task classification: {error}')
    if response is None:
        raise RuntimeError('Type Put Type_Is returned neither a response nor an error')
