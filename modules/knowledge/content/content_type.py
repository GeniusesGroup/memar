#!/usr/bin/env python3
# For license and copyright information please see the LEGAL file in the code repository
"""The stable Type identity used to classify Content records."""
from __future__ import annotations
from importlib import import_module
from pathlib import Path

CONTENT_TYPE_IDENTIFIER = '20261126-T170000.812693089Z-BE809260FC143028'


def classify(identifier: str, project: Path, *, wiring=None, services=None) -> None:
    """Classify a new Content identifier through the registered Type service."""
    del wiring  # Graph opening and Type_Is ownership belong to Computer Type/Memory.
    if services is None:
        services = import_module('modules.process.service.composition').process_services()
    type_edges = import_module('modules.math.type.services.put-type-is.put_type_is')
    type_service = services.get_by_id(type_edges.SERVICE_IDENTIFIER)
    if type_service is None:
        raise RuntimeError('the registered Type Put Type_Is service is missing')
    response, error = type_service.Do(type_edges.Put_Type_Is_Request(
        identifier, CONTENT_TYPE_IDENTIFIER, Path(project),
    ))
    if error is not None:
        raise RuntimeError(f'Type Put Type_Is refused Content classification: {error}')
    if response is None:
        raise RuntimeError('Type Put Type_Is returned neither a response nor an error')
