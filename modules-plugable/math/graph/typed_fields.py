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
from modules.math.type.errors.registry import Unknown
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

    @staticmethod
    def _binding_method(bindings: Any, snake_name: str, khayyam_name: str) -> Callable[..., Any]:
        method = getattr(bindings, snake_name, None) or getattr(bindings, khayyam_name, None)
        if not callable(method):
            raise ValueError(Bad.FIELDS.summary())
        return method

    @staticmethod
    def _successful_value(value: Any) -> Any:
        if isinstance(value, tuple):
            if len(value) == 2 and value[1] is None:
                return value[0]
            if len(value) == 3 and value[2] is None:
                return value[0], value[1]
            raise ValueError(Bad.FIELDS.summary())
        return value

    @classmethod
    def encode_bound_fields(cls, fields: Any, bindings: Any) -> bytes | Refused:
        """Frame Field Variables using the Codec for each Field's parent value Type."""
        encoded: list[dict[str, str]] = []
        get_write_codec = cls._binding_method(bindings, 'get_write_codec', 'GetWriteCodec')
        for field in fields:
            try:
                field_type_id = cls._type_id_of(field)
                get_parent = getattr(field, 'Get__ParentTypeIdentifier', None) or getattr(field, 'get_parent_type_identifier', None)
                get_value = getattr(field, 'Get', None) or getattr(field, 'get', None)
                if not callable(get_parent) or not callable(get_value):
                    return Refused(Refusal.MALFORMED, Bad.FIELDS.summary())
                parent_type_id = get_parent()
                value = get_value()
                if type(parent_type_id) is not bytes or len(parent_type_id) != 16 or cls._type_id_of(value) != parent_type_id:
                    return Refused(Refusal.MALFORMED, Bad.FIELDS.summary())
                try:
                    field_spelling = text(field_type_id)
                except (ValueError, Identifier_Error_InvalidBytes, Identifier_Error_InvalidValue, TypeError):
                    return Refused(Refusal.MALFORMED, Bad.FIELDS.summary())
                selected = get_write_codec(field)
                if isinstance(selected, tuple) and len(selected) == 3 and selected[2] is None:
                    selected = selected[:2]
                if not isinstance(selected, tuple) or len(selected) != 2:
                    return Refused(Refusal.MALFORMED, Bad.FIELDS.summary())
                format_name, codec = selected
                if not isinstance(format_name, str) or not format_name:
                    return Refused(Refusal.MALFORMED, Bad.FIELDS.summary())
                encoder = getattr(codec, 'encode', None) or getattr(codec, 'EncodeValue', None)
                if not callable(encoder):
                    return Refused(Refusal.MALFORMED, Bad.FIELDS.summary())
                value_bytes = encoder(value)
                if type(value_bytes) is not bytes:
                    return Refused(Refusal.MALFORMED, Bad.FIELDS.summary())
            except Exception:
                return Refused(Refusal.MALFORMED, Bad.FIELDS.summary())
            encoded.append({
                'variable_type_identifier': field_spelling,
                'format': format_name,
                'encoded': base64.b64encode(value_bytes).decode('ascii'),
            })
        return json.dumps(encoded, ensure_ascii=False, separators=(',', ':'), sort_keys=True).encode('utf-8')

    @classmethod
    def decode_bound_fields(cls, payload: bytes, bindings: Any) -> list[Any] | Refused:
        """Restore fresh Field Variables and decode into each Field's exposed value."""
        try:
            records = json.loads(payload)
        except (json.JSONDecodeError, UnicodeDecodeError, TypeError):
            return Refused(Refusal.MALFORMED, Bad.FIELDS.summary())
        if not isinstance(records, list):
            return Refused(Refusal.MALFORMED, Bad.FIELDS.summary())

        resolve_type = cls._binding_method(bindings, 'resolve_type', 'ResolveType')
        new_field = cls._binding_method(bindings, 'new_field', 'NewField')
        get_read_codec = cls._binding_method(bindings, 'get_read_codec', 'GetReadCodec')
        restored: list[Any] = []
        for record in records:
            if not isinstance(record, dict) or set(record) != {'variable_type_identifier', 'format', 'encoded'}:
                legacy_codecs = getattr(bindings, 'legacy_codecs', None) or getattr(bindings, 'codecs', None)
                legacy_decoder = getattr(legacy_codecs, 'decode_fields', None)
                if callable(legacy_decoder):
                    return legacy_decoder(payload)
                return Refused(Refusal.MALFORMED, Bad.FIELDS.summary())
            try:
                field_type_id = parse(record['variable_type_identifier'])
            except (ValueError, Identifier_Error_InvalidBytes, Identifier_Error_InvalidValue, TypeError):
                return Refused(Refusal.MALFORMED, Bad.FIELDS.summary())
            format_name, encoded = record['format'], record['encoded']
            if not isinstance(format_name, str) or not format_name or not isinstance(encoded, str):
                return Refused(Refusal.MALFORMED, Bad.FIELDS.summary())
            try:
                field_type = cls._successful_value(resolve_type(field_type_id))
                field = cls._successful_value(new_field(field_type))
                if cls._type_id_of(field) != field_type_id:
                    return Refused(Refusal.MALFORMED, Bad.FIELDS.summary())
                get_parent = getattr(field, 'Get__ParentTypeIdentifier', None) or getattr(field, 'get_parent_type_identifier', None)
                get_value = getattr(field, 'Get', None) or getattr(field, 'get', None)
                if not callable(get_parent) or not callable(get_value):
                    return Refused(Refusal.MALFORMED, Bad.FIELDS.summary())
                parent_type_id = get_parent()
                value = get_value()
                if type(parent_type_id) is not bytes or len(parent_type_id) != 16 or cls._type_id_of(value) != parent_type_id:
                    return Refused(Refusal.MALFORMED, Bad.FIELDS.summary())
                codec = cls._successful_value(get_read_codec(field, format_name))
                source = base64.b64decode(encoded, validate=True)
                decoder = getattr(codec, 'decode', None) or getattr(codec, 'DecodeValue', None)
                if not callable(decoder):
                    return Refused(Refusal.MALFORMED, Bad.FIELDS.summary())
                result = decoder(value, source)
                if result is not None:
                    return Refused(Refusal.MALFORMED, Bad.FIELDS.summary())
            except Exception:
                return Refused(Refusal.MALFORMED, Bad.FIELDS.summary())
            restored.append(field)
        return restored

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
