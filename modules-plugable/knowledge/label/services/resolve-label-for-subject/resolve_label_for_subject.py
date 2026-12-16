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
from modules.identity.identifier.spelling import parse
from modules.knowledge.label.primitive.label import Label, LabelRegistry
from modules.knowledge.label.primitive.declared_label import DeclaredLabel

SERVICE_IDENTIFIER = '20261127-T000000.114622899Z-96924B6C35A9B6B4'
_declarations = import_module('modules.knowledge.label.services.declarations')
_resolve = import_module('modules-plugable.knowledge.label.widgets.resolve-for-subject.resolve-for-subject')
_distance = import_module('modules.knowledge.text.services.text-distance.text_distance').distance
_wiring = import_module('modules-plugable.knowledge.label.services.graph-wiring.graph_wiring')


def registry_for(project: Path) -> tuple[LabelRegistry, tuple]:
    declarations = _declarations.declared(project)
    definitions = {member.id: member.definition() for member in DeclaredLabel.all_declared() if member.id}
    definitions.update((item.definition.label.id, item.definition) for item in declarations)
    declared = tuple(definitions.values())
    return LabelRegistry((), declared=declared, plain=declared), declarations


@dataclass(frozen=True)
class Label_Resolve_For_Subject_Request:
    subject: str
    word: str
    project: Path

    def GetSubjectIdentifier(self) -> str:
        return self.subject

    def GetLabelWord(self) -> str:
        return self.word

    def GetProjectPath(self) -> Path:
        return self.project


@dataclass(frozen=True)
class Label_Resolve_For_Subject_Response:
    label: Label

    def GetLabel(self) -> Label:
        return self.label


class Label_Resolve_For_Subject_Handler_Error(Exception):
    """An invocation refusal carried separately from the success response."""


class Resolve_Label_For_Subject:

    def __init__(self, opener=None) -> None:
        self.opener = opener or _wiring.wired_opener

    def GetServiceIdentifier(self):
        return SERVICE_IDENTIFIER

    def GetTypeIdentifier(self):
        return self.GetServiceIdentifier()

    def summary(self) -> str:
        return 'Resolve Label for Subject'

    def GetWeight(self):
        return Weight_Normal

    @service_invocation
    def Invoke(self, request: Label_Resolve_For_Subject_Request) -> tuple[Label_Resolve_For_Subject_Response | None, Exception | None]:
        try:
            subject = request.GetSubjectIdentifier()
            word = request.GetLabelWord()
            project = Path(request.GetProjectPath())
            if not subject or not word:
                raise ValueError(f'service {SERVICE_IDENTIFIER} needs subject Identifier and written Label')
            graph = self.opener().open_graph(project)
            registry, declarations = registry_for(project)
            root = project if project.is_dir() else None
            label = _resolve.check(graph, parse(str(subject)), registry, str(word), _distance, declarations, root)
            return Label_Resolve_For_Subject_Response(label), None
        except SystemExit as refused:
            return None, Label_Resolve_For_Subject_Handler_Error(str(refused))
        except Exception as refused:
            return None, Label_Resolve_For_Subject_Handler_Error(str(refused))

    def HandleIncoming(self, socket, request: Label_Resolve_For_Subject_Request) -> tuple[Label_Resolve_For_Subject_Response | None, Exception | None]:
        del socket
        return self.Invoke(request)
