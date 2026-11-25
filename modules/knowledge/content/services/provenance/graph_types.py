#!/usr/bin/env python3
# For license and copyright information please see the LEGAL file in the code repository
from __future__ import annotations
from modules.identity.identifier.errors.invalid_value import Identifier_Error_InvalidValue
from modules.identity.identifier.spelling import parse, text
from datetime import datetime, timezone
from importlib import import_module
from modules.identity.identifier.adopt import adopt_name
_m_side = import_module('modules-plugable.math.graph.side_structural')
_REL = 'memar://modules/knowledge/content/services/provenance/relation/'
_FIELD = 'memar://modules/knowledge/content/services/provenance/field/'
_NODE = 'memar://modules/knowledge/content/node/'
_USER = 'memar://modules/identity/user/node/'
_ISSUED = datetime(2026, 11, 16, 14, 16, 40, tzinfo=timezone.utc)
PRODUCED_BY = adopt_name(_REL + 'produced_by', _ISSUED)
PRODUCES = adopt_name(_REL + 'produces', _ISSUED)
FIELD_AUTHOR = text(adopt_name(_FIELD + 'author', _ISSUED))
FIELD_MODEL_VERSION = text(adopt_name(_FIELD + 'model_version', _ISSUED))
FIELD_BAG_CONTENT_IDS = text(adopt_name(_FIELD + 'bag_content_ids', _ISSUED))
FIELD_ADAPTOR = text(adopt_name(_FIELD + 'adaptor', _ISSUED))


def content_node(content_id: str) -> bytes:
    try:
        return parse(str(content_id))
    except Identifier_Error_InvalidValue:
        return adopt_name(_NODE + str(content_id), _ISSUED)


def user_node(user_id: str) -> bytes:
    return adopt_name(_USER + str(user_id), _ISSUED)


def fields_bytes(author: str, model_version: str, bag_content_ids: tuple[str, ...], adaptor: str) -> bytes:
    return _m_side.encode_fields_map({
        FIELD_AUTHOR: author,
        FIELD_MODEL_VERSION: model_version,
        FIELD_BAG_CONTENT_IDS: ','.join(bag_content_ids),
        FIELD_ADAPTOR: adaptor,
    })


def fields_of(value: bytes) -> dict:
    raw = _m_side.fields_map_or_refuse(value if isinstance(value, bytes) else b'') or {}
    bag = raw[FIELD_BAG_CONTENT_IDS]
    ids = tuple((part for part in bag.split(',') if part)) if bag else ()
    return {
        'author': raw[FIELD_AUTHOR],
        'model_version': raw[FIELD_MODEL_VERSION],
        'bag_content_ids': ids,
        'adaptor': raw[FIELD_ADAPTOR],
    }
