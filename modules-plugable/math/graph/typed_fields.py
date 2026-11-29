# For license and copyright information please see the LEGAL file in the code repository
from __future__ import annotations
import base64
import json
from dataclasses import dataclass
from importlib import import_module
from typing import Any, Callable
from modules.identity.identifier.spelling import parse, text
from modules.identity.identifier.errors.invalid_value import Identifier_Error_InvalidValue
from modules.identity.identifier.errors.value import Identifier_Error_InvalidBytes
from modules.computer.types.errors.errors import Unknown
_m_graph = import_module('modules-plugable.math.graph.graph')
_m_errors = import_module('modules-plugable.math.graph.errors.errors')
Bad = _m_errors.Bad
Refusal = _m_graph.Refusal
Refused = _m_graph.Refused

@dataclass(frozen=True)
class _Binding:
    new_variable: Callable[[bytes, Any], Any]
    get_value: Callable[[Any], Any]
    new_value: Callable[[], Any]
    codec: Any

class _Graph_Variable_Codecs:
    """Bind declaration identities to Variables and declared-value Types to Codecs."""

    def __init__(self, types: Any) -> None:
        self._types = types
        self._bindings: dict[tuple[bytes, bytes, str], _Binding] = {}

    def _registered_value_type(self, declaration_type_id: bytes) -> bytes | None:
        declaration = self._types.get_by_id(declaration_type_id)
        if isinstance(declaration, (Unknown, Identifier_Error_InvalidBytes)):
            return None
        get_value_type = getattr(declaration, 'get_declared_value_type_identifier', None)
        if not callable(get_value_type):
            return None
        try:
            value_type_id = get_value_type()
        except Exception:
            return None
        if not isinstance(value_type_id, bytes):
            return None
        value_type = self._types.get_by_id(value_type_id)
        if isinstance(value_type, (Unknown, Identifier_Error_InvalidBytes)):
            return None
        return value_type_id

    def register(
        self,
        declaration_type_id: bytes,
        value_type_id: bytes,
        format_name: str,
        new_variable: Callable[[bytes, Any], Any],
        get_value: Callable[[Any], Any],
        new_value: Callable[[], Any],
        codec: Any,
    ) -> None:
        declared_value_type_id = self._registered_value_type(declaration_type_id)
        value_type = self._types.get_by_id(value_type_id)
        if (
            declared_value_type_id != value_type_id
            or isinstance(value_type, (Unknown, Identifier_Error_InvalidBytes))
            or not isinstance(format_name, str)
            or not format_name
            or not callable(new_variable)
            or not callable(get_value)
            or not callable(new_value)
            or not callable(getattr(codec, 'encode', None))
            or not callable(getattr(codec, 'decode', None))
        ):
            raise ValueError(Bad.FIELDS.summary())
        key = (declaration_type_id, value_type_id, format_name)
        if key in self._bindings:
            raise ValueError(Bad.FIELDS.summary())
        self._bindings[key] = _Binding(new_variable, get_value, new_value, codec)

    def encode_fields(self, variables: Any, formats: dict[bytes, str]) -> bytes | Refused:
        encoded: list[dict[str, str]] = []
        seen_variable_ids: set[bytes] = set()
        for variable in variables:
            declaration_type_id = getattr(variable, 'type_id', None)
            variable_id = getattr(variable, 'variable_id', None)
            if (
                not isinstance(declaration_type_id, bytes)
                or not isinstance(variable_id, bytes)
                or isinstance(self._types.get_by_id(declaration_type_id), (Unknown, Identifier_Error_InvalidBytes))
            ):
                return Refused(Refusal.MALFORMED, Bad.FIELDS.summary())
            value_type_id = self._registered_value_type(declaration_type_id)
            format_name = formats.get(value_type_id) if value_type_id is not None else None
            binding = self._bindings.get((declaration_type_id, value_type_id, format_name)) if isinstance(format_name, str) and value_type_id is not None else None
            try:
                key = text(declaration_type_id)
                variable_spelling = text(variable_id)
            except (ValueError, Identifier_Error_InvalidBytes, Identifier_Error_InvalidValue):
                return Refused(Refusal.MALFORMED, Bad.FIELDS.summary())
            if binding is None or variable_id in seen_variable_ids:
                return Refused(Refusal.MALFORMED, Bad.FIELDS.summary())
            try:
                value = binding.get_value(variable)
                if getattr(value, 'type_id', None) != value_type_id:
                    return Refused(Refusal.MALFORMED, Bad.FIELDS.summary())
                source = binding.codec.encode(value)
            except Exception:
                return Refused(Refusal.MALFORMED, Bad.FIELDS.summary())
            if not isinstance(source, bytes):
                return Refused(Refusal.MALFORMED, Bad.FIELDS.summary())
            encoded.append({
                'declaration_type_identifier': key,
                'variable_identifier': variable_spelling,
                'format': format_name,
                'encoded': base64.b64encode(source).decode('ascii'),
            })
            seen_variable_ids.add(variable_id)
        return json.dumps(encoded, ensure_ascii=False, separators=(',', ':'), sort_keys=True).encode('utf-8')

    def decode_fields(self, payload: bytes) -> list[Any] | Refused:
        try:
            values = json.loads(payload)
        except (json.JSONDecodeError, UnicodeDecodeError, TypeError):
            return Refused(Refusal.MALFORMED, Bad.FIELDS.summary())
        if not isinstance(values, list):
            return Refused(Refusal.MALFORMED, Bad.FIELDS.summary())
        variables: list[Any] = []
        seen_variable_ids: set[bytes] = set()
        for encoded_value in values:
            try:
                if not isinstance(encoded_value, dict) or set(encoded_value) != {
                    'declaration_type_identifier', 'variable_identifier', 'format', 'encoded'
                }:
                    return Refused(Refusal.MALFORMED, Bad.FIELDS.summary())
                declaration_type_id = parse(encoded_value['declaration_type_identifier'])
                variable_id = parse(encoded_value['variable_identifier'])
            except (ValueError, Identifier_Error_InvalidBytes, Identifier_Error_InvalidValue, TypeError):
                return Refused(Refusal.MALFORMED, Bad.FIELDS.summary())
            if variable_id in seen_variable_ids:
                return Refused(Refusal.MALFORMED, Bad.FIELDS.summary())
            if isinstance(self._types.get_by_id(declaration_type_id), (Unknown, Identifier_Error_InvalidBytes)):
                return Refused(Refusal.MALFORMED, Bad.FIELDS.summary())
            value_type_id = self._registered_value_type(declaration_type_id)
            if value_type_id is None:
                return Refused(Refusal.MALFORMED, Bad.FIELDS.summary())
            format_name = encoded_value['format']
            encoded = encoded_value['encoded']
            binding = self._bindings.get((declaration_type_id, value_type_id, format_name)) if isinstance(format_name, str) else None
            if binding is None or not isinstance(encoded, str):
                return Refused(Refusal.MALFORMED, Bad.FIELDS.summary())
            try:
                source = base64.b64decode(encoded, validate=True)
                value = binding.new_value()
                if getattr(value, 'type_id', None) != value_type_id:
                    return Refused(Refusal.MALFORMED, Bad.FIELDS.summary())
                result = binding.codec.decode(value, source)
                if result is not None:
                    return result
                variable = binding.new_variable(variable_id, value)
            except Exception:
                return Refused(Refusal.MALFORMED, Bad.FIELDS.summary())
            if getattr(variable, 'type_id', None) != declaration_type_id or getattr(variable, 'variable_id', None) != variable_id:
                return Refused(Refusal.MALFORMED, Bad.FIELDS.summary())
            try:
                restored_value = binding.get_value(variable)
            except Exception:
                return Refused(Refusal.MALFORMED, Bad.FIELDS.summary())
            if getattr(restored_value, 'type_id', None) != value_type_id:
                return Refused(Refusal.MALFORMED, Bad.FIELDS.summary())
            variables.append(variable)
            seen_variable_ids.add(variable_id)
        return variables
