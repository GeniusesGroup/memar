#!/usr/bin/env python3
# For license and copyright information please see the LEGAL file in the code repository
from __future__ import annotations
from importlib import import_module

Attach_Label = import_module('modules-plugable.knowledge.label.services.attach-label-service.attach_label_service').Attach_Label
Detach_Label = import_module('modules-plugable.knowledge.label.services.detach-label-service.detach_label_service').Detach_Label
Read_Labels = import_module('modules-plugable.knowledge.label.services.read-labels-service.read_labels_service').Read_Labels
wired_opener = import_module('modules-plugable.management.task.services.graph-wiring.graph_wiring').wired_opener


def register_services(services, opener=None) -> None:
    opener = opener or wired_opener
    services.register(Attach_Label(opener))
    services.register(Detach_Label(opener))
    services.register(Read_Labels(opener))
