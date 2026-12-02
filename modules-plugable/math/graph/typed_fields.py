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
    new_instance: Callable[[], Any]
    codec: Any


@dataclass(frozen=True)
class _Legacy_Binding:
    target_type_id: bytes
    new_instance: Callable[[], Any]
    codec: Any


class _Graph_Typed_Fields_Codecs:
    """Bind each value Type and codec format to a fresh-instance factory.

    Types lookup resolves the Type definition; it does not instantiate a value.
    The explicit factory supplies that separate construction step. Each persisted
    member records its Type_Identifier, codec format, and encoded value bytes.
    """

    def __init__(self, types: Any) -> None:
        self._types = types
        self._bindings: dict[tuple[bytes, str], _Binding] = {}
        self._legacy_bindings: dict[tuple[bytes, bytes, str], _Legacy_Binding] = {}

    def _registered_type(self, type_id: bytes) -> bool:
        return not isinstance(self._types.get_by_id(type_id), (Unknown, Identifier_Error_InvalidBytes))

    def register(self, type_id: bytes, format_name: str, new_instance: Callable[[], Any], codec: Any) -> None:
        if (
            not isinstance(type_id, bytes) or not self._registered_type(type_id)
            or not isinstance(format_name, str) or not format_name
            or not callable(new_instance)
            or not callable(getattr(codec, 'encode', None))
            or not callable(getattr(codec, 'decode', None))
        ):
            raise ValueError(Bad.FIELDS.summary())
        key = (type_id, format_name)
        if key in self._bindings:
            raise ValueError(Bad.FIELDS.summary())
        self._bindings[key] = _Binding(new_instance, codec)

    def register_legacy(
        self,
        declaration_type_id: bytes,
        value_type_id: bytes,
        target_type_id: bytes,
        format_name: str,
        new_instance: Callable[[], Any],
        codec: Any,
    ) -> None:
        """Register conversion for the older declaration/value-Type payload."""
        declaration = self._types.get_by_id(declaration_type_id)
        get_value_type = getattr(declaration, 'get_declared_value_type_identifier', None)
        if (
            isinstance(declaration, (Unknown, Identifier_Error_InvalidBytes))
            or not callable(get_value_type) or get_value_type() != value_type_id
            or not self._registered_type(target_type_id)
            or not isinstance(format_name, str) or not format_name
            or not callable(new_instance)
            or not callable(getattr(codec, 'decode', None))
        ):
            raise ValueError(Bad.FIELDS.summary())
        key = (declaration_type_id, value_type_id, format_name)
        if key in self._legacy_bindings:
            raise ValueError(Bad.FIELDS.summary())
        self._legacy_bindings[key] = _Legacy_Binding(target_type_id, new_instance, codec)

    def encode_fields(self, values: Any, formats: dict[bytes, str]) -> bytes | Refused:
        encoded: list[dict[str, str]] = []
        for value in values:
            type_id = self._type_id_of(value)
            try:
                spelling = text(type_id)
            except (ValueError, Identifier_Error_InvalidBytes, Identifier_Error_InvalidValue, TypeError):
                return Refused(Refusal.MALFORMED, Bad.FIELDS.summary())
            format_name = formats.get(type_id)
            binding = self._bindings.get((type_id, format_name)) if isinstance(format_name, str) else None
            if not isinstance(type_id, bytes) or not self._registered_type(type_id) or binding is None:
                return Refused(Refusal.MALFORMED, Bad.FIELDS.summary())
            try:
                source = binding.codec.encode(value)
            except Exception:
                return Refused(Refusal.MALFORMED, Bad.FIELDS.summary())
            if not isinstance(source, bytes):
                return Refused(Refusal.MALFORMED, Bad.FIELDS.summary())
            encoded.append({
                'type_identifier': spelling,
                'format': format_name,
                'encoded': base64.b64encode(source).decode('ascii'),
            })
        return json.dumps(encoded, ensure_ascii=False, separators=(',', ':'), sort_keys=True).encode('utf-8')

    def decode_fields(self, payload: bytes) -> list[Any] | Refused:
        try:
            values = json.loads(payload)
        except (json.JSONDecodeError, UnicodeDecodeError, TypeError):
            return Refused(Refusal.MALFORMED, Bad.FIELDS.summary())
        if not isinstance(values, list):
            return Refused(Refusal.MALFORMED, Bad.FIELDS.summary())
        restored: list[Any] = []
        for item in values:
            if not isinstance(item, dict):
                return Refused(Refusal.MALFORMED, Bad.FIELDS.summary())
            if set(item) == {'type_identifier', 'format', 'encoded'}:
                result = self._decode_typed(item['type_identifier'], item['format'], item['encoded'])
            elif set(item) == {'declaration_type_identifier', 'variable_identifier', 'format', 'encoded'}:
                result = self._decode_legacy(item)
            else:
                return Refused(Refusal.MALFORMED, Bad.FIELDS.summary())
            if isinstance(result, Refused):
                return result
            restored.append(result)
        return restored

    def _decode_typed(self, type_spelling: Any, format_name: Any, encoded: Any) -> Any | Refused:
        try:
            type_id = parse(type_spelling)
        except (ValueError, Identifier_Error_InvalidBytes, Identifier_Error_InvalidValue, TypeError):
            return Refused(Refusal.MALFORMED, Bad.FIELDS.summary())
        binding = self._bindings.get((type_id, format_name)) if isinstance(format_name, str) else None
        if not self._registered_type(type_id) or binding is None or not isinstance(encoded, str):
            return Refused(Refusal.MALFORMED, Bad.FIELDS.summary())
        try:
            source = base64.b64decode(encoded, validate=True)
            instance = binding.new_instance()
            if self._type_id_of(instance) != type_id:
                return Refused(Refusal.MALFORMED, Bad.FIELDS.summary())
            result = binding.codec.decode(instance, source)
            if result is not None:
                return result
        except Exception:
            return Refused(Refusal.MALFORMED, Bad.FIELDS.summary())
        return instance

    def _decode_legacy(self, item: dict[str, Any]) -> Any | Refused:
        try:
            declaration_type_id = parse(item['declaration_type_identifier'])
        except (ValueError, Identifier_Error_InvalidBytes, Identifier_Error_InvalidValue, TypeError):
            return Refused(Refusal.MALFORMED, Bad.FIELDS.summary())
        declaration = self._types.get_by_id(declaration_type_id)
        get_value_type = getattr(declaration, 'get_declared_value_type_identifier', None)
        value_type_id = get_value_type() if callable(get_value_type) else None
        format_name, encoded = item['format'], item['encoded']
        binding = self._legacy_bindings.get((declaration_type_id, value_type_id, format_name)) if isinstance(format_name, str) else None
        if binding is None or not isinstance(encoded, str):
            return Refused(Refusal.MALFORMED, Bad.FIELDS.summary())
        target = self._bindings.get((binding.target_type_id, format_name))
        if target is None:
            return Refused(Refusal.MALFORMED, Bad.FIELDS.summary())
        try:
            source = base64.b64decode(encoded, validate=True)
            instance = binding.new_instance()
            if self._type_id_of(instance) != binding.target_type_id:
                return Refused(Refusal.MALFORMED, Bad.FIELDS.summary())
            result = binding.codec.decode(instance, source)
            if result is not None:
                return result
        except Exception:
            return Refused(Refusal.MALFORMED, Bad.FIELDS.summary())
        return instance

    @staticmethod
    def _type_id_of(value: Any) -> bytes:
        getter = getattr(value, 'get_type_identifier', None) or getattr(value, 'GetTypeIdentifier', None)
        return getter() if callable(getter) else getattr(value, 'type_id', getattr(value, 'type_identifier', None))
