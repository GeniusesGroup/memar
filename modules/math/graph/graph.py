#!/usr/bin/env python3
# For license and copyright information please see the LEGAL file in the code repository
from __future__ import annotations
from dataclasses import dataclass
import hashlib
import json
import struct
from typing import Any, Iterable
from importlib import import_module

_store = import_module('modules.math.graph._entries')
ABSENT = _store.ABSENT
Committed = _store.Committed
Conflict = _store.Conflict
Found = _store.Found
Refused = _store.Refused
Unavailable = _store.Unavailable
_ID_LENGTH = 16
_U64 = struct.Struct('>Q')
_CURSOR_MAGIC = b'GEP1'
_CURSOR_BODY = struct.Struct('>4s16s16sB?16sQ49s')
_CURSOR_CHECKSUM = 16
_GRAPH_ADDRESS_PREFIX = b'\x01graph/core/v1/'
_MISSING = object()

def layable(store: Any) -> bool:
    parameters = store.parameters
    return parameters.address_length is None and not parameters.dense and parameters.value_length is None

def _successor(prefix: bytes) -> bytes:
    value = bytearray(prefix)
    for index in range(len(value) - 1, -1, -1):
        if value[index] != 0xff:
            value[index] += 1
            return bytes(value[:index + 1])
    raise ValueError('address prefix has no finite upper bound')

class Graph_Error(Exception):

    def __init__(self, code: str, detail: str='') -> None:
        super().__init__(detail or code)
        self.code = code
        self.detail = detail

@dataclass(frozen=True)
class Graph_Node:
    type: Any
    identifier: bytes

    def GetNodeIdentifier(self) -> bytes:
        return self.identifier

    def GetTypeIdentifier(self) -> bytes:
        return _type_identifier(self.type)

@dataclass(frozen=True)
class Graph_Edge:
    type: Any
    identifier: bytes
    fields: Any

    def GetGraphEdgeIdentifier(self) -> bytes:
        return self.identifier

    def GetTypeIdentifier(self) -> bytes:
        return _type_identifier(self.type)

    def GetFields(self) -> Any:
        return self.fields

@dataclass(frozen=True)
class Graph_Slice:
    source: Graph_Node
    edge: Graph_Edge
    target: Graph_Node

    def GetSourceNode(self) -> Graph_Node:
        return self.source

    def GetEdge(self) -> Graph_Edge:
        return self.edge

    def GetTargetNode(self) -> Graph_Node:
        return self.target

@dataclass(frozen=True)
class Graph_Edge_Record:
    source_identifier: bytes
    edge: Graph_Edge
    target_identifier: bytes

    def GetSourceIdentifier(self) -> bytes:
        return self.source_identifier

    def GetEdge(self) -> Graph_Edge:
        return self.edge

    def GetTargetIdentifier(self) -> bytes:
        return self.target_identifier

@dataclass(frozen=True)
class Graph_Edge_Page:
    records: tuple[Graph_Edge_Record, ...]
    revision: bytes
    next_cursor: bytes | None

def _type_identifier(value: Any) -> bytes:
    getter = getattr(value, 'GetTypeIdentifier', None) or getattr(value, 'get_type_identifier', None)
    result = getter() if callable(getter) else getattr(value, 'type_identifier', getattr(value, 'type_id', None))
    if type(result) is not bytes or len(result) != _ID_LENGTH:
        raise Graph_Error('InvalidIdentifier', 'Type_Identifier must be 16 bytes')
    return result

def _identifier(value: Any, getter_name: str, attribute: str) -> bytes:
    getter = getattr(value, getter_name, None)
    result = getter() if callable(getter) else getattr(value, attribute, None)
    if type(result) is not bytes or len(result) != _ID_LENGTH:
        raise Graph_Error('InvalidIdentifier', f'{attribute} must be 16 bytes')
    return result

def _dereference(reference: Any) -> Any:
    return reference

class Graph_Store:

    def __init__(self, store: Any, graph_identifier: bytes, runtime_bindings: Any) -> None:
        self._check_identifier(graph_identifier, 'Graph_Identifier')
        if runtime_bindings is None or not all((callable(getattr(runtime_bindings, name, None)) or callable(getattr(runtime_bindings, alt, None))
                                                 for name, alt in (('resolve_type', 'ResolveType'), ('new_field', 'NewField'), ('get_write_codec', 'GetWriteCodec'), ('get_read_codec', 'GetReadCodec')))):
            raise Graph_Error('RuntimeBindingsUnavailable')
        if not isinstance(store, _store.Graph_Entries):
            raise Graph_Error('GraphPersistenceUnavailable', 'a bound Graph persistence is required')
        self._store = store
        self._graph_identifier = graph_identifier
        self._runtime = runtime_bindings
        self._prefix = _GRAPH_ADDRESS_PREFIX + graph_identifier + b'/'
        self._upper = _successor(self._prefix)

    @classmethod
    def from_engine(cls, engine: Any, graph_identifier: bytes, runtime_bindings: Any) -> Graph_Store:
        cls._check_identifier(graph_identifier, 'Graph_Identifier')
        entries = _store.Graph_Entries(engine, _GRAPH_ADDRESS_PREFIX + graph_identifier + b'/')
        return cls(entries, graph_identifier, runtime_bindings)

    @staticmethod
    def _check_identifier(identifier: bytes, name: str) -> None:
        if type(identifier) is not bytes or len(identifier) != _ID_LENGTH:
            raise Graph_Error('InvalidIdentifier', f'{name} must be 16 bytes')

    def GetGraphIdentifier(self) -> bytes:
        return self._graph_identifier

    def GetGraphNodes(self) -> _Graph_Nodes:
        return _Graph_Nodes(self)

    def GetGraphEdges(self) -> _Graph_Edges:
        return _Graph_Edges(self)

    def close(self) -> None:
        close = getattr(self._store, 'close', None)
        if callable(close):
            close()

    def _key(self, local: bytes) -> bytes:
        return self._prefix + local

    def _node_key(self, identifier: bytes) -> bytes:
        return self._key(b'N' + identifier)

    def _edge_key(self, identifier: bytes) -> bytes:
        return self._key(b'E' + identifier)

    def _revision_key(self) -> bytes:
        return self._key(b'R')

    def _index_key(self, incoming: bool, endpoint: bytes, type_identifier: bytes, edge_identifier: bytes) -> bytes:
        return self._key((b'I' if incoming else b'O') + endpoint + type_identifier + edge_identifier)

    def _get(self, address: bytes) -> bytes | None:
        answer = self._store.get((address,))
        if isinstance(answer, (Refused, Unavailable)):
            raise Graph_Error('StoreUnavailable', repr(answer))
        item = answer[0]
        if isinstance(item, Found):
            return item.value
        if isinstance(item, _store.Absent):
            return None
        raise Graph_Error('StoreUnavailable', f'unknown Store read result {item!r}')

    def _read_node(self, identifier: bytes) -> dict[str, Any] | None:
        self._check_identifier(identifier, 'Graph_Node_Identifier')
        value = self._get(self._node_key(identifier))
        if value is None or value == b'\x00':
            return None
        try:
            return json.loads(value)
        except (json.JSONDecodeError, UnicodeDecodeError):
            raise Graph_Error('StoreMalformed', 'stored Graph Node is malformed')

    def _read_edge(self, identifier: bytes) -> dict[str, Any] | None:
        self._check_identifier(identifier, 'Graph_Edge_Identifier')
        value = self._get(self._edge_key(identifier))
        if value is None or value == b'\x00':
            return None
        try:
            return json.loads(value)
        except (json.JSONDecodeError, UnicodeDecodeError):
            raise Graph_Error('StoreMalformed', 'stored Graph Edge is malformed')

    def _resolve_type(self, identifier: bytes) -> Any:
        resolver = getattr(self._runtime, 'resolve_type', None) or getattr(self._runtime, 'ResolveType', None)
        if not callable(resolver):
            raise Graph_Error('RuntimeBindingsUnavailable', 'Graph Runtime Bindings has no ResolveType')
        try:
            value = resolver(identifier)
        except Exception as error:
            raise Graph_Error('TypeUnavailable', str(error))
        if isinstance(value, tuple) and len(value) == 2 and value[1] is None:
            value = value[0]
        if value is None or _type_identifier(value) != identifier:
            raise Graph_Error('TypeUnavailable', 'ResolveType did not return the canonical Type for the requested identifier')
        return value

    def _encode_fields(self, fields: Any) -> bytes:
        codec_support = import_module('modules-plugable.math.graph.typed_fields')
        try:
            value = codec_support._Graph_Typed_Fields_Codecs.encode_bound_fields(fields, self._runtime)
        except Exception as error:
            raise Graph_Error('FieldsInvalid', str(error))
        if isinstance(value, codec_support.Refused):
            raise Graph_Error('FieldsInvalid', repr(value))
        if type(value) is not bytes:
            raise Graph_Error('FieldsInvalid', 'Field Codec framing must return bytes')
        return value

    def _decode_fields(self, encoded: bytes) -> Any:
        codec_support = import_module('modules-plugable.math.graph.typed_fields')
        try:
            values = codec_support._Graph_Typed_Fields_Codecs.decode_bound_fields(encoded, self._runtime)
        except Exception as error:
            raise Graph_Error('FieldsUnavailable', str(error))
        if isinstance(values, (codec_support.Refused, Refused, Unavailable)):
            raise Graph_Error('FieldsUnavailable', repr(values))
        return values

    def _node_from_record(self, identifier: bytes, record: dict[str, Any]) -> Graph_Node:
        type_identifier = bytes.fromhex(record['type_identifier'])
        return Graph_Node(self._resolve_type(type_identifier), identifier)

    def _edge_from_record(self, identifier: bytes, record: dict[str, Any]) -> Graph_Edge:
        type_identifier = bytes.fromhex(record['type_identifier'])
        encoded_fields = bytes.fromhex(record['fields'])
        return Graph_Edge(self._resolve_type(type_identifier), identifier, self._decode_fields(encoded_fields))

    def _revision(self) -> tuple[int, bytes | None]:
        value = self._get(self._revision_key())
        if value is None:
            return 0, None
        if len(value) != 8:
            raise Graph_Error('StoreMalformed', 'stored Graph revision is not eight bytes')
        return int.from_bytes(value, 'big'), value

    def _commit(self, extra_expect: Iterable[tuple[bytes, Any]], writes: Iterable[tuple[bytes, bytes]],
                expected_revision: bytes | None | object=_MISSING) -> Graph_Error | None:
        extra = dict(extra_expect)
        write_values = tuple(writes)
        revision, current_revision_value = self._revision()
        if revision == (1 << 64) - 1:
            return Graph_Error('RevisionExhausted')
        if expected_revision is _MISSING:
            expected_revision = current_revision_value
        expected = dict(extra)
        expected[self._revision_key()] = ABSENT if expected_revision is None else _store.token(expected_revision)
        batch = self._store.batch(tuple(expected.items()), write_values + ((self._revision_key(), (revision + 1).to_bytes(8, 'big')),))
        if isinstance(batch, Committed):
            return None
        if isinstance(batch, Conflict):
            return Graph_Error('GraphChanged', 'a graph membership or edge changed during mutation')
        if isinstance(batch, (Refused, Unavailable)):
            return Graph_Error('StoreUnavailable', repr(batch))
        return Graph_Error('StoreUnavailable', f'unknown Store batch result {batch!r}')

    def _node_payload(self, node: Any) -> tuple[bytes, bytes, dict[str, str]]:
        identifier = _identifier(node, 'GetNodeIdentifier', 'identifier')
        type_identifier = _type_identifier(node)
        self._resolve_type(type_identifier)
        encoded = json.dumps({'type_identifier': type_identifier.hex()}, separators=(',', ':'), sort_keys=True).encode('utf-8')
        return identifier, type_identifier, {'value': encoded.hex()}

    def AddNode(self, node: Any) -> Graph_Error | None:
        try:
            _, revision_value = self._revision()
            identifier, _, payload = self._node_payload(node)
            address = self._node_key(identifier)
            current = self._get(address)
            if current not in (None, b'\x00'):
                return Graph_Error('NodeIdentifierAlreadyExists')
            expected = ABSENT if current is None else _store.token(current)
            return self._commit(((address, expected),), ((address, bytes.fromhex(payload['value'])),), revision_value)
        except Graph_Error as error:
            return error

    def RemoveNode(self, identifier: bytes) -> Graph_Error | None:
        try:
            _, revision_value = self._revision()
            self._check_identifier(identifier, 'Graph_Node_Identifier')
            address = self._node_key(identifier)
            current = self._get(address)
            if current is None or current == b'\x00':
                return Graph_Error('NodeNotFound')
            if self._has_incident_edges(identifier):
                return Graph_Error('NodeHasIncidentEdges')
            return self._commit(((address, _store.token(current)),), ((address, b'\x00'),), revision_value)
        except Graph_Error as error:
            return error

    def AddEdge(self, slice_: Any) -> Graph_Error | None:
        try:
            _, revision_value = self._revision()
            source = slice_.GetSourceNode()
            edge = slice_.GetEdge()
            target = slice_.GetTargetNode()
            source_id = _identifier(source, 'GetNodeIdentifier', 'identifier')
            target_id = _identifier(target, 'GetNodeIdentifier', 'identifier')
            source_record = self._read_node(source_id)
            target_record = self._read_node(target_id)
            if source_record is None or target_record is None:
                return Graph_Error('EdgeEndpointNodeNotFound')
            edge_id = _identifier(edge, 'GetGraphEdgeIdentifier', 'identifier')
            edge_type = _type_identifier(edge)
            self._resolve_type(edge_type)
            fields = edge.GetFields() if callable(getattr(edge, 'GetFields', None)) else getattr(edge, 'fields', ())
            encoded_fields = self._encode_fields(fields)
            payload = json.dumps({
                'source_identifier': source_id.hex(), 'target_identifier': target_id.hex(),
                'type_identifier': edge_type.hex(), 'fields': encoded_fields.hex(),
            }, separators=(',', ':'), sort_keys=True).encode('utf-8')
            edge_address = self._edge_key(edge_id)
            existing = self._get(edge_address)
            if existing not in (None, b'\x00'):
                return Graph_Error('EdgeIdentifierAlreadyExists')
            source_address = self._node_key(source_id)
            target_address = self._node_key(target_id)
            source_raw = self._get(source_address)
            target_raw = source_raw if source_address == target_address else self._get(target_address)
            if source_raw is None or source_raw == b'\x00' or target_raw is None or target_raw == b'\x00':
                return Graph_Error('EdgeEndpointNodeNotFound')
            index_out = self._index_key(False, source_id, edge_type, edge_id)
            index_in = self._index_key(True, target_id, edge_type, edge_id)
            index_out_value = self._get(index_out)
            index_in_value = self._get(index_in)
            if index_out_value == b'\x01' or index_in_value == b'\x01':
                return Graph_Error('EdgeIdentifierAlreadyExists')
            expected = {
                edge_address: ABSENT if existing is None else _store.token(existing),
                source_address: _store.token(source_raw),
                target_address: _store.token(target_raw),
                index_out: ABSENT if index_out_value is None else _store.token(index_out_value),
                index_in: ABSENT if index_in_value is None else _store.token(index_in_value),
            }
            return self._commit(expected.items(), ((edge_address, payload), (index_out, b'\x01'), (index_in, b'\x01')), revision_value)
        except Graph_Error as error:
            return error
        except Exception as error:
            return Graph_Error('EdgeInvalid', str(error))

    def RemoveEdge(self, identifier: bytes) -> Graph_Error | None:
        try:
            _, revision_value = self._revision()
            edge_id = self._checked_edge_identifier(identifier)
            edge_address = self._edge_key(edge_id)
            edge_value = self._get(edge_address)
            if edge_value is None or edge_value == b'\x00':
                return Graph_Error('EdgeNotFound')
            record = json.loads(edge_value)
            source = bytes.fromhex(record['source_identifier'])
            target = bytes.fromhex(record['target_identifier'])
            edge_type = bytes.fromhex(record['type_identifier'])
            out_key = self._index_key(False, source, edge_type, edge_id)
            in_key = self._index_key(True, target, edge_type, edge_id)
            out_value, in_value = self._get(out_key), self._get(in_key)
            if out_value != b'\x01' or in_value != b'\x01':
                return Graph_Error('StoreMalformed', 'Graph Edge incidence index is missing')
            return self._commit(
                ((edge_address, _store.token(edge_value)), (out_key, _store.token(out_value)), (in_key, _store.token(in_value))),
                ((edge_address, b'\x00'), (out_key, b'\x00'), (in_key, b'\x00')),
                revision_value,
            )
        except Graph_Error as error:
            return error
        except (json.JSONDecodeError, KeyError, ValueError) as error:
            return Graph_Error('StoreMalformed', str(error))

    def _checked_edge_identifier(self, identifier: bytes) -> bytes:
        self._check_identifier(identifier, 'Graph_Edge_Identifier')
        return identifier

    def GetSliceForEdge(self, identifier: bytes) -> tuple[Graph_Slice | None, Graph_Error | None]:
        try:
            edge_id = self._checked_edge_identifier(identifier)
            record = self._read_edge(edge_id)
            if record is None:
                return None, Graph_Error('EdgeNotFound')
            source_id = bytes.fromhex(record['source_identifier'])
            target_id = bytes.fromhex(record['target_identifier'])
            source_record = self._read_node(source_id)
            target_record = self._read_node(target_id)
            if source_record is None or target_record is None:
                return None, Graph_Error('StoreMalformed', 'stored Graph Edge has a missing endpoint Node')
            source = self._node_from_record(source_id, source_record)
            target = self._node_from_record(target_id, target_record)
            edge = self._edge_from_record(edge_id, record)
            return Graph_Slice(source, edge, target), None
        except Graph_Error as error:
            return None, error
        except (KeyError, ValueError) as error:
            return None, Graph_Error('StoreMalformed', str(error))

    def _active_index_addresses(self, incoming: bool, endpoint: bytes, edge_type: bytes | None=None) -> tuple[bytes, ...]:
        self._check_identifier(endpoint, 'Graph_Node_Identifier')
        direction = b'I' if incoming else b'O'
        local_prefix = direction + endpoint + (b'' if edge_type is None else edge_type)
        lower = self._key(local_prefix)
        upper = _successor(lower)
        addresses = self._store.list(from_=lower, to=upper)
        if isinstance(addresses, (Refused, Unavailable)):
            raise Graph_Error('StoreUnavailable', repr(addresses))
        active = []
        for address in addresses:
            value = self._get(address)
            if value == b'\x01':
                active.append(address)
        return tuple(active)

    def _has_incident_edges(self, identifier: bytes) -> bool:
        return bool(self._active_index_addresses(False, identifier) or self._active_index_addresses(True, identifier))

    def Adjacent(self, source: bytes, target: bytes) -> tuple[bool, Graph_Error | None]:
        try:
            source_record, target_record = self._read_node(source), self._read_node(target)
            if source_record is None or target_record is None:
                return False, Graph_Error('NodeNotFound')
            for index in self._active_index_addresses(False, source):
                edge_id = index[-_ID_LENGTH:]
                record = self._read_edge(edge_id)
                if record is not None and bytes.fromhex(record['target_identifier']) == target:
                    return True, None
            return False, None
        except Graph_Error as error:
            return False, error

    def OutgoingNeighbors(self, source: bytes) -> tuple[_Graph_Nodes | None, Graph_Error | None]:
        try:
            if self._read_node(source) is None:
                return None, Graph_Error('NodeNotFound')
            targets: set[bytes] = set()
            for index in self._active_index_addresses(False, source):
                record = self._read_edge(index[-_ID_LENGTH:])
                if record is not None:
                    targets.add(bytes.fromhex(record['target_identifier']))
            return _Graph_Nodes(self, targets), None
        except Graph_Error as error:
            return None, error

    def VisitOutgoingSlices(self, source: bytes, visitor: Any) -> Graph_Error | None:
        nodes, error = self.OutgoingNeighbors(source)
        if error is not None:
            return error
        del nodes
        try:
            for index in self._active_index_addresses(False, source):
                slice_, error = self.GetSliceForEdge(index[-_ID_LENGTH:])
                if error is not None:
                    return error
                visit = getattr(visitor, 'Visit', None) or getattr(visitor, 'visit', None)
                if not callable(visit):
                    return Graph_Error('VisitorInvalid')
                answer = visit(slice_)
                if isinstance(answer, tuple):
                    next_, callback_error = answer
                    if callback_error is not None:
                        return callback_error
                    if not next_:
                        break
                elif answer is False:
                    break
            return None
        except Graph_Error as error:
            return error
        except Exception as error:
            return Graph_Error('VisitorFailed', str(error))

    def SetEdgeFields(self, identifier: bytes, fields: Any) -> Graph_Error | None:
        try:
            _, revision_value = self._revision()
            edge_id = self._checked_edge_identifier(identifier)
            record = self._read_edge(edge_id)
            if record is None:
                return Graph_Error('EdgeNotFound')
            encoded = self._encode_fields(fields)
            updated = dict(record)
            updated['fields'] = encoded.hex()
            address = self._edge_key(edge_id)
            current = self._get(address)
            if current is None or current == b'\x00':
                return Graph_Error('EdgeNotFound')
            return self._commit(((address, _store.token(current)),), ((address, json.dumps(updated, separators=(',', ':'), sort_keys=True).encode('utf-8')),), revision_value)
        except Graph_Error as error:
            return error

    @staticmethod
    def _cursor(graph_id: bytes, endpoint: bytes, incoming: bool, type_id: bytes | None, revision: int, index_key: bytes) -> bytes:
        if len(index_key) != 49:
            raise Graph_Error('QueryStale', 'Graph edge cursor key is malformed')
        body = _CURSOR_BODY.pack(_CURSOR_MAGIC, graph_id, endpoint, int(incoming), type_id is not None,
                                 type_id or bytes(16), revision, index_key)
        return body + hashlib.sha256(body).digest()[:_CURSOR_CHECKSUM]

    @staticmethod
    def _decode_cursor(cursor: bytes) -> tuple[bytes, bytes, bool, bytes | None, int, bytes]:
        if type(cursor) is not bytes or len(cursor) != _CURSOR_BODY.size + _CURSOR_CHECKSUM:
            raise Graph_Error('QueryStale', 'Graph edge cursor is malformed')
        body, checksum = cursor[:-_CURSOR_CHECKSUM], cursor[-_CURSOR_CHECKSUM:]
        if hashlib.sha256(body).digest()[:_CURSOR_CHECKSUM] != checksum:
            raise Graph_Error('QueryStale', 'Graph edge cursor is malformed')
        magic, graph_id, endpoint, incoming, has_type, type_id, revision, index_key = _CURSOR_BODY.unpack(body)
        if magic != _CURSOR_MAGIC or incoming not in (0, 1):
            raise Graph_Error('QueryStale', 'Graph edge cursor is malformed')
        return graph_id, endpoint, bool(incoming), type_id if has_type else None, revision, index_key

    def ListEdgesByEndpoint(self, endpoint: bytes, edge_type: bytes | None, incoming: bool, limit: int,
                            cursor: bytes | None=None) -> Graph_Edge_Page:
        if type(limit) is not int or not 1 <= limit <= 256:
            raise Graph_Error('QueryLimitInvalid')
        self._check_identifier(endpoint, 'Graph_Node_Identifier')
        if edge_type is not None:
            self._check_identifier(edge_type, 'Type_Identifier')
        if type(incoming) is not bool:
            raise Graph_Error('QueryLimitInvalid', 'incoming must be Boolean')
        last_key = None
        if cursor is not None:
            cursor_graph, cursor_endpoint, cursor_incoming, cursor_type, cursor_revision, last_key = self._decode_cursor(cursor)
            if (cursor_graph, cursor_endpoint, cursor_incoming, cursor_type) != (self._graph_identifier, endpoint, incoming, edge_type):
                raise Graph_Error('QueryStale', 'Graph edge cursor belongs to another query')
            expected_anchor_prefix = (b'I' if incoming else b'O') + endpoint + (edge_type or b'')
            if type(last_key) is not bytes or len(last_key) != 49 or not last_key.startswith(expected_anchor_prefix):
                raise Graph_Error('QueryStale', 'Graph edge cursor anchor does not match its query')
        before, _ = self._revision()
        if cursor is not None and cursor_revision != before:
            raise Graph_Error('QueryStale', 'Graph changed after this cursor was issued')
        if self._read_node(endpoint) is None:
            raise Graph_Error('NodeNotFound')
        direction = b'I' if incoming else b'O'
        local_prefix = direction + endpoint + (b'' if edge_type is None else edge_type)
        lower = self._key(local_prefix)
        upper = _successor(lower)
        after = None if last_key is None else self._key(last_key)
        records: list[Graph_Edge_Record] = []
        returned_keys: list[bytes] = []
        has_more = False
        scan_after = after
        expected_length = len(lower) + (0 if edge_type is not None else _ID_LENGTH) + _ID_LENGTH
        while True:
            addresses = self._store.list(from_=lower, to=upper, after=scan_after, limit=limit + 1)
            if isinstance(addresses, (Refused, Unavailable)):
                raise Graph_Error('StoreUnavailable', repr(addresses))
            if not isinstance(addresses, tuple):
                raise Graph_Error('StoreMalformed', 'Graph incidence query did not return an address tuple')
            if any(type(address) is not bytes or not address.startswith(lower) or len(address) != expected_length
                   for address in addresses):
                raise Graph_Error('StoreMalformed', 'Graph incidence query returned a malformed index')
            if any(left >= right for left, right in zip(addresses, addresses[1:])):
                raise Graph_Error('StoreMalformed', 'Graph incidence query returned unordered or duplicate addresses')
            if scan_after is not None and any(address <= scan_after for address in addresses):
                raise Graph_Error('StoreMalformed', 'Graph incidence query did not advance after its bound')
            if not addresses:
                break
            for address in addresses:
                scan_after = address
                marker = self._get(address)
                if marker == b'\x00' or marker is None:
                    continue
                if marker != b'\x01':
                    raise Graph_Error('StoreMalformed', 'Graph incidence marker has an unknown value')
                edge_id = address[-_ID_LENGTH:]
                record = self._read_edge(edge_id)
                if record is None:
                    raise Graph_Error('StoreMalformed', 'active Graph incidence has no active Edge')
                try:
                    source_identifier = bytes.fromhex(record['source_identifier'])
                    target_identifier = bytes.fromhex(record['target_identifier'])
                    record_type_identifier = bytes.fromhex(record['type_identifier'])
                except (KeyError, TypeError, ValueError) as error:
                    raise Graph_Error('StoreMalformed', 'active Graph Edge has malformed identity fields') from error
                if any(len(value) != _ID_LENGTH for value in
                       (source_identifier, target_identifier, record_type_identifier)):
                    raise Graph_Error('StoreMalformed', 'active Graph Edge has an invalid identifier length')
                indexed_type_identifier = edge_type if edge_type is not None else address[-2 * _ID_LENGTH:-_ID_LENGTH]
                indexed_endpoint_identifier = target_identifier if incoming else source_identifier
                if (indexed_endpoint_identifier != endpoint or record_type_identifier != indexed_type_identifier
                        or (edge_type is not None and record_type_identifier != edge_type)):
                    raise Graph_Error('StoreMalformed', 'active Graph incidence does not match its Edge record')
                edge_record = Graph_Edge_Record(
                    source_identifier,
                    self._edge_from_record(edge_id, record),
                    target_identifier,
                )
                if len(records) == limit:
                    has_more = True
                    break
                records.append(edge_record)
                returned_keys.append(address)
            if has_more or len(addresses) < limit + 1:
                break
        after_revision, _ = self._revision()
        if before != after_revision:
            raise Graph_Error('QueryStale', 'Graph changed while assembling this page')
        next_cursor = None
        if has_more and returned_keys:
            next_cursor = self._cursor(self._graph_identifier, endpoint, incoming, edge_type,
                                       before, returned_keys[-1][len(self._prefix):])
        return Graph_Edge_Page(tuple(records), before.to_bytes(8, 'big'), next_cursor)

    def _edge_index_addresses(self, incoming: bool, endpoint: bytes, edge_type: bytes | None=None) -> tuple[bytes, ...]:
        local_prefix = (b'I' if incoming else b'O') + endpoint + (b'' if edge_type is None else edge_type)
        lower = self._key(local_prefix)
        upper = _successor(lower)
        values = self._store.list(from_=lower, to=upper)
        if isinstance(values, (Refused, Unavailable)):
            raise Graph_Error('StoreUnavailable', repr(values))
        return tuple(each for each in values if self._get(each) == b'\x01')

class _Graph_Nodes:

    def __init__(self, graph: Graph_Store, identifiers: Iterable[bytes] | None=None) -> None:
        self.graph = graph
        self._identifiers = None if identifiers is None else frozenset(identifiers)

    def ContainsNode(self, identifier: bytes) -> bool:
        if self._identifiers is not None and identifier not in self._identifiers:
            return False
        return self.graph._read_node(identifier) is not None

    def GetNode(self, identifier: bytes) -> tuple[Graph_Node | None, Graph_Error | None]:
        try:
            if self._identifiers is not None and identifier not in self._identifiers:
                return None, Graph_Error('NodeNotFound')
            record = self.graph._read_node(identifier)
            if record is None:
                return None, Graph_Error('NodeNotFound')
            return self.graph._node_from_record(identifier, record), None
        except Graph_Error as error:
            return None, error
        except Exception as error:
            return None, Graph_Error('NodeUnavailable', str(error))

class _Graph_Edges:

    def __init__(self, graph: Graph_Store) -> None:
        self.graph = graph

    def ContainsEdge(self, identifier: bytes) -> bool:
        return self.graph._read_edge(identifier) is not None

    def GetEdge(self, identifier: bytes) -> tuple[Graph_Edge | None, Graph_Error | None]:
        try:
            record = self.graph._read_edge(identifier)
            if record is None:
                return None, Graph_Error('EdgeNotFound')
            return self.graph._edge_from_record(identifier, record), None
        except Graph_Error as error:
            return None, error
        except Exception as error:
            return None, Graph_Error('EdgeUnavailable', str(error))

