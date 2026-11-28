# For license and copyright information please see the LEGAL file in the code repository
from __future__ import annotations
import base64
import json
from dataclasses import dataclass
from importlib import import_module
from typing import Any, Callable
from modules.identity.identifier.spelling import parse, text
from modules.identity.identifier.errors.value import Identifier_Error_InvalidBytes
from modules.computer.types.errors.errors import Unknown
_m_graph = import_module('modules-plugable.math.graph.graph')
_m_errors = import_module('modules-plugable.math.graph.errors.errors')
_m_side = import_module('modules-plugable.math.graph.side_structural')
Bad = _m_errors.Bad
Refusal = _m_graph.Refusal
Refused = _m_graph.Refused

@dataclass(frozen=True)
class _Binding:
    new_field: Callable[[], Any]
    codec: Any

class _Graph_Field_Codecs:

    def __init__(self, types: Any) -> None:
        self._types = types
        self._bindings: dict[tuple[bytes, str], _Binding] = {}

    def register(self, type_id: bytes, format_name: str, new_field: Callable[[], Any], codec: Any) -> None:
        registered = self._types.get_by_id(type_id)
        if isinstance(registered, (Unknown, Identifier_Error_InvalidBytes)):
            raise ValueError(Bad.FIELDS.summary())
        if not isinstance(format_name, str) or not format_name or not callable(new_field):
            raise ValueError(Bad.FIELDS.summary())
        if not callable(getattr(codec, 'encode', None)) or not callable(getattr(codec, 'decode', None)):
            raise ValueError(Bad.FIELDS.summary())
        key = (type_id, format_name)
        if key in self._bindings:
            raise ValueError(Bad.FIELDS.summary())
        self._bindings[key] = _Binding(new_field, codec)

    def encode_fields(self, fields: Any, formats: dict[bytes, str]) -> bytes | Refused:
        encoded: dict[str, dict[str, str]] = {}
        for field in fields:
            type_id = getattr(field, 'type_id', None)
            if not isinstance(type_id, bytes) or isinstance(self._types.get_by_id(type_id), (Unknown, Identifier_Error_InvalidBytes)):
                return Refused(Refusal.MALFORMED, Bad.FIELDS.summary())
            format_name = formats.get(type_id)
            binding = self._bindings.get((type_id, format_name))
            if binding is None or text(type_id) in encoded:
                return Refused(Refusal.MALFORMED, Bad.FIELDS.summary())
            try:
                value = binding.codec.encode(field)
            except Exception:
                return Refused(Refusal.MALFORMED, Bad.FIELDS.summary())
            if not isinstance(value, bytes):
                return Refused(Refusal.MALFORMED, Bad.FIELDS.summary())
            encoded[text(type_id)] = {
                'format': format_name,
                'encoded': base64.b64encode(value).decode('ascii'),
            }
        return json.dumps(encoded, ensure_ascii=False, separators=(',', ':'), sort_keys=True).encode('utf-8')

    def decode_fields(self, payload: bytes) -> list[Any] | Refused:
        values = _m_side.fields_map_or_refuse(payload)
        if values is None:
            return Refused(Refusal.MALFORMED, Bad.FIELDS.summary())
        fields: list[Any] = []
        for type_spelling, value in values.items():
            try:
                type_id = parse(type_spelling)
            except (ValueError, Identifier_Error_InvalidBytes):
                return Refused(Refusal.MALFORMED, Bad.FIELDS.summary())
            registered = self._types.get_by_id(type_id)
            if isinstance(registered, (Unknown, Identifier_Error_InvalidBytes)):
                return Refused(Refusal.MALFORMED, Bad.FIELDS.summary())
            if not isinstance(value, dict) or set(value) != {'format', 'encoded'}:
                return Refused(Refusal.MALFORMED, Bad.FIELDS.summary())
            format_name = value['format']
            encoded = value['encoded']
            binding = self._bindings.get((type_id, format_name)) if isinstance(format_name, str) else None
            if binding is None or not isinstance(encoded, str):
                return Refused(Refusal.MALFORMED, Bad.FIELDS.summary())
            try:
                source = base64.b64decode(encoded, validate=True)
                field = binding.new_field()
                if getattr(field, 'type_id', None) != type_id:
                    return Refused(Refusal.MALFORMED, Bad.FIELDS.summary())
                result = binding.codec.decode(field, source)
            except Exception:
                return Refused(Refusal.MALFORMED, Bad.FIELDS.summary())
            if result is not None:
                return result
            fields.append(field)
        return fields
