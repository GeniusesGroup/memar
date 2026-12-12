#!/usr/bin/env python3
# For license and copyright information please see the LEGAL file in the code repository
from __future__ import annotations
from importlib import import_module
from typing import Any

List_Edges_By_Endpoint = import_module(
    'modules.math.graph.services.list-edges-by-endpoint.list_edges_by_endpoint'
).List_Edges_By_Endpoint


def register_graph_services(services: Any, graph_runtime: Any) -> List_Edges_By_Endpoint:
    """Register Graph handlers into the caller's invocation-scoped Process registry."""
    if services is None or not callable(getattr(services, 'register', None)):
        raise TypeError('a Process service registry is required')
    if graph_runtime is None:
        raise ValueError('an invocation-scoped Graph runtime is required')
    service = List_Edges_By_Endpoint(graph_runtime=graph_runtime)
    services.register(service)
    return service
