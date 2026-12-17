#!/usr/bin/env python3
# For license and copyright information please see the LEGAL file in the code repository
from __future__ import annotations
from importlib import import_module
from pathlib import Path
from modules.knowledge.content.labels.Topic import Label_Topic
from modules.identity.identifier.spelling import parse

TASK_TYPE_IDENTIFIER = '20261126-T173000.934904167Z-B84C8B29237BDE0F'


def classify(identifier: str, project: Path, *, graph_runtime=None, services=None) -> None:
    """Type a Task and declare only its Topic and Status Label policy."""
    if graph_runtime is None:
        memory = import_module('bundles.memar.services.memory.memory')
        graph_runtime = memory.legacy_graph_invocation_runtime(project)
    if services is None:
        services = import_module('modules.process.service.services.register-service.composition').process_services()
    allow_module = import_module('modules-plugable.knowledge.label.services.allow-label.allow-label')
    allow_service = services.get_by_id(allow_module.SERVICE_IDENTIFIER)
    if allow_service is None:
        raise RuntimeError('the Label domain Allow Label service is not registered')
    status_kind = import_module('modules-plugable.knowledge.label.status.labels.Status').Label_Status
    for kind in (Label_Topic, status_kind):
        allow_service.Invoke(thing=TASK_TYPE_IDENTIFIER, word=kind.id, project=project)
    type_edges = import_module('modules.math.type.services.put-type-is.put_type_is')
    response, error = type_edges.invoke_put_type_is(
        parse(identifier), parse(TASK_TYPE_IDENTIFIER), graph_runtime,
    )
    if error is not None:
        raise RuntimeError(f'Type Put Type_Is refused Task classification: {error}')
    if response is None:
        raise RuntimeError('Type Put Type_Is returned neither a response nor an error')
