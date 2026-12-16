#!/usr/bin/env python3
# For license and copyright information please see the LEGAL file in the code repository
from __future__ import annotations

from modules.process.scheduler.primitive.invocation import service_invocation
from modules.process.scheduler.primitive.weight import Weight_Normal
from dataclasses import dataclass
from datetime import datetime, timezone
from importlib import import_module
from pathlib import Path
from modules.identity.identifier.adopt import service_id
from modules.knowledge.label.primitive.declared_label import DeclaredLabel

SERVICE_IDENTIFIER = '20261127-T000000.581827650Z-9DF5829709E3614C'
_allow = import_module('modules-plugable.knowledge.label.services.allow-label.allow-label')
_label_kind = import_module('modules.knowledge.label.labels.LabelKind').Label_LabelKind
_wiring = import_module('modules-plugable.knowledge.label.services.graph-wiring.graph_wiring')


@dataclass(frozen=True)
class Ensure_Allowed_Label_Kinds_Request:
    subject: str
    project: Path

    def GetSubjectIdentifier(self) -> str:
        return self.subject

    def GetProjectPath(self) -> Path:
        return self.project


@dataclass(frozen=True)
class Ensure_Allowed_Label_Kinds_Response:
    pass


class Ensure_Allowed_Label_Kinds_Handler_Error(Exception):
    """An invocation refusal carried separately from the success response."""


class Ensure_Allowed_Label_Kinds:

    def __init__(self, opener=None) -> None:
        self.opener = opener or _wiring.wired_opener

    def GetServiceIdentifier(self):
        return SERVICE_IDENTIFIER

    def GetTypeIdentifier(self):
        return self.GetServiceIdentifier()

    def summary(self) -> str:
        return 'Ensure Allowed Label Kinds'

    def GetWeight(self):
        return Weight_Normal

    @service_invocation
    def Invoke(self, request: Ensure_Allowed_Label_Kinds_Request) -> tuple[Ensure_Allowed_Label_Kinds_Response | None, Exception | None]:
        try:
            subject = request.GetSubjectIdentifier()
            project = Path(request.GetProjectPath())
            if not subject:
                raise ValueError(f'service {SERVICE_IDENTIFIER} needs subject Identifier')
            DeclaredLabel.ensure_under('modules')
            allow = _allow.Allow_Label(self.opener)
            for kind in DeclaredLabel.having(_label_kind):
                allow.Invoke(thing=subject, word=kind.id, project=project)
            return Ensure_Allowed_Label_Kinds_Response(), None
        except SystemExit as refused:
            return None, Ensure_Allowed_Label_Kinds_Handler_Error(str(refused))
        except Exception as refused:
            return None, Ensure_Allowed_Label_Kinds_Handler_Error(str(refused))

    def HandleIncoming(self, socket, request: Ensure_Allowed_Label_Kinds_Request) -> tuple[Ensure_Allowed_Label_Kinds_Response | None, Exception | None]:
        del socket
        return self.Invoke(request)
