#!/usr/bin/env python3
# For license and copyright information please see the LEGAL file in the code repository
from __future__ import annotations
from modules.identity.identifier.errors.invalid_value import Identifier_Error_InvalidValue
from modules.identity.identifier.spelling import parse, text
from datetime import datetime, timezone
from importlib import import_module
from modules.identity.identifier.adopt import adopt_name
_m_side = import_module('modules-plugable.math.graph.side_structural')
_REL = 'memar://modules/knowledge/content/edges/preparation/relation/'
_FIELD = 'memar://modules/knowledge/content/edges/preparation/field/'
_NODE = 'memar://modules/knowledge/content/node/'
_ARTIFACT = 'memar://modules/knowledge/content/edges/preparation/artifact/'
_ISSUED = datetime(2026, 11, 16, 14, 16, 7, tzinfo=timezone.utc)
HAS_PREPARATION = adopt_name(_REL + 'has_preparation', _ISSUED)
PREPARATION_OF = adopt_name(_REL + 'preparation_of', _ISSUED)
FIELD_ARTIFACT_ID = text(adopt_name(_FIELD + 'artifact_id', _ISSUED))
FIELD_KIND = text(adopt_name(_FIELD + 'kind', _ISSUED))
FIELD_PREPARED_FROM = text(adopt_name(_FIELD + 'prepared_from_hash', _ISSUED))
FIELD_PREPARER_TAG = text(adopt_name(_FIELD + 'preparer_tag', _ISSUED))
FIELD_BODY = text(adopt_name(_FIELD + 'body', _ISSUED))


def content_node(content_id: str) -> bytes:
    try:
        return parse(str(content_id))
    except Identifier_Error_InvalidValue:
        return adopt_name(_NODE + str(content_id), _ISSUED)


def artifact_node(artifact_id: str) -> bytes:
    return adopt_name(_ARTIFACT + str(artifact_id), _ISSUED)


def fields_bytes(artifact_id: str, kind: str, prepared_from_hash: bytes, preparer_tag: str, body) -> bytes:
    return _m_side.encode_fields_map({
        FIELD_ARTIFACT_ID: artifact_id,
        FIELD_KIND: kind,
        FIELD_PREPARED_FROM: prepared_from_hash.hex(),
        FIELD_PREPARER_TAG: preparer_tag,
        FIELD_BODY: body,
    })


def fields_of(value: bytes) -> dict:
    raw = _m_side.fields_map_or_refuse(value if isinstance(value, bytes) else b'') or {}
    return {
        'artifact_id': raw[FIELD_ARTIFACT_ID],
        'kind': raw[FIELD_KIND],
        'prepared_from_hash': bytes.fromhex(raw[FIELD_PREPARED_FROM]),
        'preparer_tag': raw[FIELD_PREPARER_TAG],
        'body': raw[FIELD_BODY],
    }
