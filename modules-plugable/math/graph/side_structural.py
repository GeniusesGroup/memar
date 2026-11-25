#!/usr/bin/env python3
# For license and copyright information please see the LEGAL file in the code repository
from __future__ import annotations
from modules.identity.identifier.spelling import is_text, parse, text as identifier_text
import json
from datetime import datetime, timezone
from typing import Any
from modules.identity.identifier.adopt import adopt_name
_BASE = 'memar://modules-plugable/computer/memory/store/graph/side/'
_ISSUED = datetime(2026, 11, 1, 19, 18, 6, tzinfo=timezone.utc)
SLOT_BYTES = adopt_name(_BASE + 'slot', _ISSUED)
TO_BYTES = adopt_name(_BASE + 'to', _ISSUED)
FIELDS_BYTES = adopt_name(_BASE + 'fields', _ISSUED)
ENDED_BYTES = adopt_name(_BASE + 'ended', _ISSUED)
SLOT_KEY = identifier_text(SLOT_BYTES)
TO_KEY = identifier_text(TO_BYTES)
FIELDS_KEY = identifier_text(FIELDS_BYTES)
ENDED_KEY = identifier_text(ENDED_BYTES)
SIDE_KEYS = frozenset({SLOT_KEY, TO_KEY, FIELDS_KEY, ENDED_KEY})

def is_identifier_text(value: str) -> bool:
    return is_text(value)

def is_relation_identifier(relation: bytes) -> bool:
    if not isinstance(relation, bytes):
        return False
    if len(relation) == 16:
        return True
    try:
        spelling = relation.decode('ascii')
    except UnicodeDecodeError:
        return False
    return is_identifier_text(spelling)

def relation_as_part_key(relation: bytes) -> bytes:
    if len(relation) == 16:
        return identifier_text(relation).encode('ascii')
    return relation

def relation_from_part_key(key: bytes) -> bytes:
    text = key.decode('ascii')
    return parse(text)

def fields_map_or_refuse(fields: bytes) -> dict[str, Any] | None:
    if not fields:
        return {}
    try:
        text = fields.decode('utf-8')
    except UnicodeDecodeError:
        return None
    try:
        parsed = json.loads(text)
    except json.JSONDecodeError:
        return None
    if not isinstance(parsed, dict):
        return None
    for key in parsed:
        if not isinstance(key, str) or not is_identifier_text(key):
            return None
    return parsed

def encode_fields_map(fields: dict[str, Any]) -> bytes:
    if not fields:
        return b''
    return json.dumps(fields, ensure_ascii=False, separators=(',', ':'), sort_keys=True).encode('utf-8')
