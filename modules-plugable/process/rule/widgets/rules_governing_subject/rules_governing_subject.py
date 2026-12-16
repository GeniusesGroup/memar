#!/usr/bin/env python3
# For license and copyright information please see the LEGAL file in the code repository
from __future__ import annotations

from modules.process.scheduler.primitive.invocation import service_invocation
from modules.process.scheduler.primitive.weight import Weight_Normal

from dataclasses import dataclass
from importlib import import_module
from typing import Any

_type_has_type_is = import_module('modules.math.type.services.has-type-is.has_type_is')
_service_type = import_module(
    'modules-plugable.process.rule.widgets.rules_governing_subject.services.list_rule_identifiers_governing_subject.labels.List_Rule_Identifiers_Governing_Subject'
).Label_List_Rule_Identifiers_Governing_Subject
SERVICE_IDENTIFIER = _service_type.id


@dataclass(frozen=True)
class List_Rule_Identifiers_Governing_Subject_Request:
    graph_identifier: bytes
    subject_identifier: bytes
    limit: int
    cursor: bytes | None = None

    def GetGraphIdentifier(self) -> bytes:
        return self.graph_identifier

    def GetSubjectIdentifier(self) -> bytes:
        return self.subject_identifier

    def GetLimit(self) -> int:
        return self.limit

    def GetCursor(self) -> tuple[bytes | None, bool]:
        return self.cursor, self.cursor is not None


@dataclass(frozen=True)
class List_Rule_Identifiers_Governing_Subject_Response:
    identifiers: tuple[bytes, ...]
    graph_revision: bytes
    next_cursor: bytes | None

    def GetRuleIdentifiers(self) -> tuple[bytes, ...]:
        return self.identifiers

    def GetGraphRevision(self) -> bytes:
        return self.graph_revision

    def GetNextCursor(self) -> tuple[bytes | None, bool]:
        return self.next_cursor, self.next_cursor is not None


class Rules_Governing_Subject_Error(Exception):
    code = 'RuleQueryUnavailable'

    def __init__(self, message: str, code: str | None = None) -> None:
        super().__init__(message)
        if code:
            self.code = code


class Rules_Governing_Subject_Invalid(Rules_Governing_Subject_Error):
    code = 'RuleQueryInvalid'


class Rules_Governing_Subject_Source_Not_Rule(Rules_Governing_Subject_Error):
    code = 'RuleGovernsSubjectSourceNotRule'


class Rules_Governing_Subject_Handler_Error(Exception):

    def __init__(self, reason: Exception) -> None:
        super().__init__(str(reason))
        self.reason = reason
        self.code = getattr(reason, 'code', 'RuleQueryUnavailable')


class Rules_Governing_Subject:
    """Rule-owned composition over the Graph and Type owner services.

    The invocation composer supplies both services already bound to its authorized
    context. This Widget never opens, inspects, or closes a Graph capability.
    """

    def __init__(
        self,
        list_edges_by_endpoint: Any,
        has_type_is: Any,
        governs_subject_type_identifier: bytes,
        rule_type_identifier: bytes,
    ) -> None:
        self.list_edges_by_endpoint = list_edges_by_endpoint
        self.has_type_is = has_type_is
        self.governs_subject_type_identifier = governs_subject_type_identifier
        self.rule_type_identifier = rule_type_identifier

    def GetServiceIdentifier(self):
        return SERVICE_IDENTIFIER

    def GetTypeIdentifier(self):
        return self.GetServiceIdentifier()

    def ListRules(
        self,
        request: List_Rule_Identifiers_Governing_Subject_Request,
    ) -> tuple[List_Rule_Identifiers_Governing_Subject_Response | None, Exception | None]:
        try:
            graph_identifier = request.GetGraphIdentifier()
            subject_identifier = request.GetSubjectIdentifier()
            limit = request.GetLimit()
            cursor, has_cursor = request.GetCursor()
            if (
                type(graph_identifier) is not bytes or len(graph_identifier) != 16
                or type(subject_identifier) is not bytes or len(subject_identifier) != 16
                or type(self.governs_subject_type_identifier) is not bytes or len(self.governs_subject_type_identifier) != 16
                or type(self.rule_type_identifier) is not bytes or len(self.rule_type_identifier) != 16
            ):
                raise Rules_Governing_Subject_Invalid('Graph, Subject, relation Type and Rule Type identifiers must be 16-byte values')
            if type(limit) is not int or not 1 <= limit <= 256:
                raise Rules_Governing_Subject_Invalid('page limit must be between 1 and 256')
            if has_cursor and (type(cursor) is not bytes or not cursor):
                raise Rules_Governing_Subject_Invalid('cursor must be a non-empty opaque byte sequence')
            if not callable(getattr(self.list_edges_by_endpoint, 'Invoke', None)):
                raise Rules_Governing_Subject_Error('Graph.List_Edges_By_Endpoint service is unavailable', code='GraphCapabilityUnavailable')
            if not callable(getattr(self.has_type_is, 'Invoke', None)):
                raise Rules_Governing_Subject_Error('Type.Has_Type_Is service is unavailable')

            graph_service = __import__(
                'modules.math.graph.services.list-edges-by-endpoint.list_edges_by_endpoint',
                fromlist=['List_Edges_By_Endpoint_Request'],
            )
            edge_request = graph_service.List_Edges_By_Endpoint_Request(
                graph_identifier=graph_identifier,
                endpoint_identifier=subject_identifier,
                edge_type_identifier=self.governs_subject_type_identifier,
                incoming=True,
                limit=limit,
                cursor=cursor if has_cursor else None,
            )
            edge_page, edge_error = self.list_edges_by_endpoint.Invoke(edge_request)
            if edge_error is not None or edge_page is None:
                reason = getattr(edge_error, 'reason', edge_error)
                if isinstance(reason, Exception):
                    raise reason
                raise Rules_Governing_Subject_Error('Graph returned no edge page')

            identifiers: list[bytes] = []
            for edge in edge_page.GetRecords():
                source_identifier = edge.GetSourceIdentifier()
                type_response, type_error = self.has_type_is.Invoke(
                    _type_has_type_is.Has_Type_Is_Request(source_identifier, self.rule_type_identifier)
                )
                if type_error is not None:
                    reason = getattr(type_error, 'reason', type_error)
                    if isinstance(reason, Exception):
                        raise reason
                    raise Rules_Governing_Subject_Error('Type.Has_Type_Is refused the Rule source')
                if type_response is None:
                    raise Rules_Governing_Subject_Error('Type.Has_Type_Is returned no response')
                present = type_response.GetPresent()
                if type(present) is not bool:
                    raise Rules_Governing_Subject_Error('Type.Has_Type_Is returned a non-Boolean result')
                if not present:
                    raise Rules_Governing_Subject_Source_Not_Rule(
                        f'Rule_Governs_Subject source {source_identifier.hex()} does not have Type_Is(Rule)'
                    )
                identifiers.append(source_identifier)

            next_cursor, has_next = edge_page.GetNextCursor()
            response = List_Rule_Identifiers_Governing_Subject_Response(
                identifiers=tuple(identifiers),
                graph_revision=edge_page.GetRevision(),
                next_cursor=next_cursor if has_next else None,
            )
            return response, None
        except Exception as refused:
            return None, Rules_Governing_Subject_Handler_Error(refused)

    def GetWeight(self):
        return Weight_Normal

    @service_invocation
    def Invoke(
        self,
        request: List_Rule_Identifiers_Governing_Subject_Request,
    ) -> tuple[List_Rule_Identifiers_Governing_Subject_Response | None, Exception | None]:
        return self.ListRules(request)
