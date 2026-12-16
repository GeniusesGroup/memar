#!/usr/bin/env python3
# For license and copyright information please see the LEGAL file in the code repository
from __future__ import annotations

from dataclasses import dataclass
from typing import Any

from modules.process.scheduler.primitive.weight import Weight_Normal


@dataclass(frozen=True)
class Service_Registration:
    """Handler-free, explicit metadata for one Process Service registration."""

    service_identifier: Any
    action_type: Any
    request_type: Any
    response_type: Any
    error_type: Any
    weight: Any = Weight_Normal

    def GetServiceIdentifier(self):
        return self.service_identifier

    def GetActionType(self):
        return self.action_type

    def GetRequestType(self):
        return self.request_type

    def GetResponseType(self):
        return self.response_type

    def GetWeight(self):
        return self.weight

    def GetErrorType(self):
        return self.error_type

