#!/usr/bin/env python3
# For license and copyright information please see the LEGAL file in the code repository
from __future__ import annotations

from importlib import import_module


def register_services(services, graph_opener=None) -> None:
    module = import_module("modules.math.type.services.put-type-is.put_type_is")
    services.register(module.Put_Type_Is())
    listing = import_module("modules.math.type.services.list-identifiers-by-type-is.list_identifiers_by_type_is")
    services.register(listing.List_Identifiers_By_Type_Is(graph_opener=graph_opener))
