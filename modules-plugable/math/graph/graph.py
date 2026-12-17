# For license and copyright information please see the LEGAL file in the code repository
from __future__ import annotations
import sys
_loaded = sys.modules[__name__]
sys.modules.setdefault('modules-plugable.math.graph.graph', _loaded)
sys.modules.setdefault('modules-plugable.math.graph.store.graph', _loaded)
from modules.identity.identifier.spelling import text
import functools
import json
import struct
from dataclasses import dataclass
from importlib import import_module
from typing import Any, Callable, Sequence
from modules.identity.identifier.errors.value import Identifier_Error_InvalidBytes
_m_store = import_module('modules.math.graph._entries')
_m_errors = import_module('modules-plugable.math.graph.errors.errors')
_m_layout_value = import_module('modules-plugable.math.graph.layout_value')
_m_address = import_module('modules-plugable.math.graph.address')
_m_side = import_module('modules-plugable.math.graph.side_structural')
_m_scoped = import_module('modules-plugable.math.graph.scoped_store')
sys.modules.setdefault('modules-plugable.math.graph.codecs.layout_value', _m_layout_value)
_legacy_prefix = 'modules-plugable.math.graph.store'
for _suffix, _module in (
    ('address', _m_address),
    ('codecs.layout_value', _m_layout_value),
    ('layout_value', _m_layout_value),
    ('errors', sys.modules['modules-plugable.math.graph.errors']),
    ('errors.errors', _m_errors),
    ('scoped_store', _m_scoped),
    ('side_structural', _m_side),
):
    sys.modules.setdefault(f'{_legacy_prefix}.{_suffix}', _module)
ABSENT = _m_store.ABSENT
Absent = _m_store.Absent
Committed = _m_store.Committed
Conflict = _m_store.Conflict
Found = _m_store.Found
Parameters = _m_store.Parameters
Refusal = _m_store.Refusal
Refused = _m_store.Refused
Unavailable = _m_store.Unavailable
token = _m_store.token
Bad = _m_errors.Bad
Graph_Error_Changed = _m_errors.Graph_Error_Changed
Graph_Error_Refused = _m_errors.Graph_Error_Refused
NotLayable = _m_errors.NotLayable
ATTEMPTS = 5
Graph_Default_Layout_Value = _m_layout_value.Graph_Default_Layout_Value
Graph_Default_Layout_Value_Codec = Graph_Default_Layout_Value
Stored_Side = _m_layout_value.Stored_Side
Stored_Edge_Value = _m_layout_value.Stored_Edge_Value
LAYOUT_COMPACT = 1
LAYOUT_PER_EDGE = 2
DIRECTION_OUT = 1
DIRECTION_IN = 2
DIRECTION_EITHER = 3
PATH_TRAIL = 1
PATH_ACYCLIC = 2
_TAG_LAYOUT = _m_address.TAG_LAYOUT
_TAG_COMPACT = _m_address.TAG_COMPACT
_TAG_PER_EDGE = _m_address.TAG_PER_EDGE
_TAG_IN_COMPACT = _m_address.TAG_IN_COMPACT
_TAG_IN_PER_EDGE = _m_address.TAG_IN_PER_EDGE
_U64 = struct.Struct('>Q')
_LAYOUT_VALUES = Graph_Default_Layout_Value()
_pack = _m_address.pack
_take = _m_address.take

LAYOUT_KEY = 'graph-layout'
GRAPH_BINDING = 'graph'
LAYOUT_WORDS = {'compact': LAYOUT_COMPACT, 'per-edge': LAYOUT_PER_EDGE}

def layout_of(project: Any) -> tuple[int | None, str]:
    preferences = import_module('modules.computer.software.edges.manifest.services.preferences')
    values = preferences.class_values_preference(project, LAYOUT_KEY)
    if values is None:
        return (None, f'`{LAYOUT_KEY}` is not `graph=layout` pairs separated by commas, each class once')
    word = values.get(GRAPH_BINDING, 'compact')
    if word not in LAYOUT_WORDS:
        return (None, f'`{word}` is not a layout of `{LAYOUT_KEY}` (' + ', '.join(LAYOUT_WORDS) + ')')
    return (LAYOUT_WORDS[word], '')

def layable(store: Any) -> bool:
    p = store.parameters
    return p.address_length is None and (not p.dense) and (p.value_length is None)

@dataclass(frozen=True)
class Graph_PutEdge:
    Layout: int
    From: bytes
    Relation: bytes
    To: bytes
    ReverseRelation: bytes = b''
    Fields: bytes = b''
    ExpectFrom: bytes = b''
    ExpectTo: bytes = b''

@dataclass(frozen=True)
class Graph_ReconcileSides:
    From: bytes
    Relation: bytes
    ReverseRelation: bytes
    WantedTos: tuple[bytes, ...]

@dataclass(frozen=True)
class Graph_EnsureSide:
    From: bytes
    Relation: bytes
    ReverseRelation: bytes
    To: bytes
    Fields: bytes = b''

@dataclass(frozen=True)
class Graph_ListSidesQuery:
    From: bytes
    Relation: bytes
    After: bytes = b''
    Limit: int = 0
    Descending: bool = False
    OrderField: bytes = b''

@dataclass(frozen=True)
class Graph_Side:
    Ref: bytes
    To: bytes
    Fields: bytes
    Token: bytes

@dataclass(frozen=True)
class Graph_GetSideQuery:
    From: bytes
    Relation: bytes
    To: bytes

@dataclass(frozen=True)
class Graph_GetSideAnswer:
    Found: bool
    Ref: bytes = b''
    Fields: bytes = b''
    Token: bytes = b''
    Err: Any = None

@dataclass(frozen=True)
class Graph_Pattern_Step:
    Direction: int
    Relation: bytes
    FromSlot: int
    ToSlot: int
    FieldPrefix: bytes = b''
    RequireFieldPrefix: bool = False
    Absent: bool = False

@dataclass(frozen=True)
class Graph_Pattern:
    SlotCount: int
    Steps: list
    BoundSlot: int = 0
    BoundVertex: bytes = b''
    HasBound: bool = False
    Limit: int = 0

@dataclass(frozen=True)
class Graph_Path_Query:
    From: bytes
    Relation: bytes
    Direction: int
    MinHops: int
    MaxHops: int
    Mode: int
    Limit: int = 0

@dataclass(frozen=True)
class Graph_Binding:
    Slot: int
    Vertex: bytes
    Side: bytes = b''
    HasSide: bool = False

class Graph_Store:

    @classmethod
    def from_engine(cls, engine: Any, layout: int, identifier: Any=None) -> Graph_Store:
        if identifier is None:
            accepts = lambda key: _m_address.parse_adj(key) is not None
            entries = _m_store.Graph_Entries(engine, b'', accepts)
        else:
            prefix = _m_address.graph_address_prefix(identifier)
            entries = _m_store.Graph_Entries(engine, prefix)
        return cls(entries, layout, identifier)

    def __init__(self, store: Any, layout: int, identifier: Any=None) -> None:
        if not layable(store):
            raise NotLayable(NotLayable().summary())
        if layout not in (LAYOUT_COMPACT, LAYOUT_PER_EDGE):
            raise NotLayable(Bad.LAYOUT.summary())
        self.graph_identifier = identifier
        self.store = store if identifier is None else _m_scoped.Graph_Address_Store(store, identifier)
        self.layout = layout
        self.parameters = Parameters(compare_and_write=store.parameters.compare_and_write)
        self.limits = store.limits
        self._types: Any = None
        self.capabilities = store.capabilities

    def get(self, addresses: Sequence[bytes]) -> Any:
        return self.store.get(addresses)

    def list(self, from_: bytes | None=None, to: bytes | None=None, after: bytes | None=None, limit: int | None=None, descending: bool=False) -> Any:
        return self.store.list(from_, to, after, limit, descending)

    def batch(self, expect: Sequence, write: Sequence) -> Any:
        return self.store.batch(expect, write)

    def state(self) -> bytes:
        return self.store.state()

    def changes(self, since: bytes) -> Any:
        return self.store.changes(since)

    def stats(self) -> Any:
        return self.store.stats()

    def at_commit_point(self, hook: Any) -> None:
        self.store.at_commit_point(hook)

    def drop_derived_structures(self) -> None:
        self.store.drop_derived_structures()

    def opener(self) -> Any:
        return self.store.opener()

    def close(self) -> None:
        close = getattr(self.store, 'close', None)
        if callable(close):
            close()

    def _layout_key(self, frm: bytes, relation: bytes) -> bytes:
        return bytes([_TAG_LAYOUT]) + _pack([frm, relation])

    def _adj_key(self, tag: int, frm: bytes, relation: bytes) -> bytes:
        return bytes([tag]) + _pack([frm, relation])

    def _per_edge_prefix(self, tag: int, frm: bytes, relation: bytes) -> bytes:
        return bytes([tag]) + _pack([frm, relation])

    def _per_edge_key(self, tag: int, frm: bytes, relation: bytes, slot: int) -> bytes:
        return self._per_edge_prefix(tag, frm, relation) + _U64.pack(slot)

    def _side_ref(self, tag: int, frm: bytes, relation: bytes, slot: int) -> bytes:
        return self._adj_key(tag, frm, relation) + _U64.pack(slot) if tag in (_TAG_COMPACT, _TAG_IN_COMPACT) else self._per_edge_key(tag, frm, relation, slot)

    def _parse_side_ref(self, ref: bytes) -> tuple[int, bytes, bytes, int] | None:
        if not ref or ref[0] not in (_TAG_COMPACT, _TAG_PER_EDGE, _TAG_IN_COMPACT, _TAG_IN_PER_EDGE):
            return None
        try:
            frm, at = _take(ref, 1)
            relation, at = _take(ref, at)
            if at + 8 != len(ref):
                return None
            slot = _U64.unpack_from(ref, at)[0]
            return (ref[0], frm, relation, slot)
        except (struct.error, IndexError):
            return None

    def _read(self, key: bytes) -> Any:
        answer = self.store.get([key])
        if isinstance(answer, (Refused, Unavailable)):
            return answer
        return answer[0]

    def _check_layout(self, frm: bytes, relation: bytes, layout: int, markers: dict[bytes, bytes]) -> Any:
        key = self._layout_key(frm, relation)
        if key in markers:
            return None if markers[key] == bytes([layout]) else Refused(Refusal.MALFORMED, Bad.LAYOUT.summary())
        held = self._read(key)
        if isinstance(held, (Refused, Unavailable)):
            return held
        if isinstance(held, Absent):
            markers[key] = bytes([layout])
            return None
        if held.value[:1] != bytes([layout]):
            return Refused(Refusal.MALFORMED, Bad.LAYOUT.summary())
        markers[key] = held.value
        return None

    def _next_slot_compact(self, sides: Sequence[Stored_Side]) -> int:
        return max((each.slot for each in sides), default=0) + 1

    def _next_slot_per_edge(self, tag: int, frm: bytes, relation: bytes) -> int | Any:
        prefix = self._per_edge_prefix(tag, frm, relation)
        keys = self.store.list(from_=prefix, to=prefix + b'\xff' * 8)
        if isinstance(keys, (Refused, Unavailable)):
            return keys
        if not keys:
            return 1
        return _U64.unpack_from(keys[-1], len(prefix))[0] + 1

    def _load_compact(self, tag: int, frm: bytes, relation: bytes, planned: dict, tokens: dict, expect_token: bytes) -> Any:
        key = self._adj_key(tag, frm, relation)
        if key in planned:
            return key
        held = self._read(key)
        if isinstance(held, (Refused, Unavailable)):
            return held
        if isinstance(held, Absent):
            planned[key] = []
            tokens[key] = expect_token if expect_token else ABSENT
        else:
            planned[key] = _LAYOUT_VALUES.unpack_compact(held.value)
            tokens[key] = expect_token if expect_token else held.token
        return key

    def put_edge(self, edge: Graph_PutEdge) -> Any:
        refs = self.put_edges([edge])
        if isinstance(refs, list):
            return refs[0]
        return refs

    def put_edges(self, edges: Sequence[Graph_PutEdge]) -> Any:
        if not edges:
            return Refused(Refusal.MALFORMED, Bad.EDGE.summary())
        for each in edges:
            if each.Layout != self.layout:
                return Refused(Refusal.MALFORMED, Bad.LAYOUT.summary())
            if not isinstance(each.From, bytes) or not isinstance(each.Relation, bytes) or not isinstance(each.To, bytes):
                return Refused(Refusal.MALFORMED, Bad.EDGE.summary())
            if not _m_side.is_relation_identifier(each.Relation):
                return Refused(Refusal.MALFORMED, Bad.RELATION.summary())
            if each.ReverseRelation and not _m_side.is_relation_identifier(each.ReverseRelation):
                return Refused(Refusal.MALFORMED, Bad.RELATION.summary())
            if not isinstance(each.Fields, bytes):
                return Refused(Refusal.MALFORMED, Bad.FIELDS.summary())
        if self.layout == LAYOUT_COMPACT:
            return self._put_edges_compact(edges)
        return self._put_edges_per_edge(edges)

    def _put_edges_compact(self, edges: Sequence[Graph_PutEdge]) -> Any:
        markers: dict[bytes, bytes] = {}
        planned: dict[bytes, list[Stored_Side]] = {}
        tokens: dict[bytes, Any] = {}
        refs: list[bytes] = []
        for each in edges:
            pairs = [(each.From, each.Relation), (each.To, each.Relation)]
            if each.ReverseRelation:
                pairs.append((each.To, each.ReverseRelation))
            for frm, relation in pairs:
                err = self._check_layout(frm, relation, LAYOUT_COMPACT, markers)
                if err is not None:
                    return err
            out_key = self._load_compact(_TAG_COMPACT, each.From, each.Relation, planned, tokens, each.ExpectFrom)
            if not isinstance(out_key, bytes):
                return out_key
            in_key = self._load_compact(_TAG_IN_COMPACT, each.To, each.Relation, planned, tokens, b'')
            if not isinstance(in_key, bytes):
                return in_key
            out_slot = self._next_slot_compact(planned[out_key])
            in_slot = self._next_slot_compact(planned[in_key])
            out_ref = self._side_ref(_TAG_COMPACT, each.From, each.Relation, out_slot)
            in_ref = self._side_ref(_TAG_IN_COMPACT, each.To, each.Relation, in_slot)
            reverse_ref = b''
            if each.ReverseRelation:
                rev_key = self._load_compact(_TAG_COMPACT, each.To, each.ReverseRelation, planned, tokens, each.ExpectTo)
                if not isinstance(rev_key, bytes):
                    return rev_key
                rev_slot = self._next_slot_compact(planned[rev_key])
                reverse_ref = self._side_ref(_TAG_COMPACT, each.To, each.ReverseRelation, rev_slot)
                planned[rev_key].append(Stored_Side(rev_slot, each.From, each.Fields, False, out_ref, b''))
            planned[out_key].append(Stored_Side(out_slot, each.To, each.Fields, False, reverse_ref, in_ref))
            planned[in_key].append(Stored_Side(in_slot, each.From, each.Fields, False, out_ref, b''))
            refs.append(out_ref)
        expect: list = []
        write: list = []
        for key, value in markers.items():
            held = self._read(key)
            if isinstance(held, Absent):
                expect.append((key, ABSENT))
                write.append((key, value))
        for key, sides in planned.items():
            expect.append((key, tokens[key]))
            write.append((key, _LAYOUT_VALUES.pack_compact(sides)))
        answer = self.store.batch(expect, write)
        if answer != Committed():
            return answer
        return refs

    def _put_edges_per_edge(self, edges: Sequence[Graph_PutEdge]) -> Any:
        guards: dict[bytes, tuple[Any, int]] = {}
        expect: list = []
        write: list = []
        refs: list[bytes] = []
        used: dict[tuple[int, bytes, bytes], int] = {}
        added: set[tuple[bytes, bytes]] = set()

        def guard(frm: bytes, relation: bytes) -> Any:
            key = self._layout_key(frm, relation)
            if key in guards:
                return None
            held = self._read(key)
            if isinstance(held, (Refused, Unavailable)):
                return held
            if isinstance(held, Absent):
                guards[key] = (ABSENT, 0)
            elif held.value[:1] != bytes([LAYOUT_PER_EDGE]) or len(held.value) not in (1, 9):
                return Refused(Refusal.MALFORMED, Bad.LAYOUT.summary())
            else:
                guards[key] = (held.token, int.from_bytes(held.value[1:], 'big'))
            return None

        def check_expected(frm: bytes, relation: bytes, expected: Any) -> Any:
            if not expected:
                return None
            sides = self.list_sides(Graph_ListSidesQuery(frm, relation))
            if isinstance(sides, (Refused, Unavailable)):
                return sides
            if expected == ABSENT:
                return Conflict(0) if sides or (frm, relation) in added else None
            return None if any(side.Token == expected for side in sides) else Conflict(0)

        for each in edges:
            pairs = [(each.From, each.Relation), (each.To, each.Relation)]
            if each.ReverseRelation:
                pairs.append((each.To, each.ReverseRelation))
            for frm, relation in pairs:
                err = guard(frm, relation)
                if err is not None:
                    return err
            for frm, relation, expected in ((each.From, each.Relation, each.ExpectFrom),
                                            (each.To, each.ReverseRelation, each.ExpectTo)):
                if relation:
                    err = check_expected(frm, relation, expected)
                    if err is not None:
                        return err

            def take(tag: int, frm: bytes, relation: bytes) -> int | Any:
                pair = (tag, frm, relation)
                if pair not in used:
                    nxt = self._next_slot_per_edge(tag, frm, relation)
                    if not isinstance(nxt, int):
                        return nxt
                    used[pair] = nxt
                else:
                    used[pair] += 1
                return used[pair]
            out_slot = take(_TAG_PER_EDGE, each.From, each.Relation)
            if not isinstance(out_slot, int):
                return out_slot
            in_slot = take(_TAG_IN_PER_EDGE, each.To, each.Relation)
            if not isinstance(in_slot, int):
                return in_slot
            out_ref = self._per_edge_key(_TAG_PER_EDGE, each.From, each.Relation, out_slot)
            in_ref = self._per_edge_key(_TAG_IN_PER_EDGE, each.To, each.Relation, in_slot)
            reverse_ref = b''
            if each.ReverseRelation:
                rev_slot = take(_TAG_PER_EDGE, each.To, each.ReverseRelation)
                if not isinstance(rev_slot, int):
                    return rev_slot
                reverse_ref = self._per_edge_key(_TAG_PER_EDGE, each.To, each.ReverseRelation, rev_slot)
                expect.append((reverse_ref, ABSENT))
                write.append((reverse_ref, _LAYOUT_VALUES.pack_per_edge(Stored_Edge_Value(each.From, each.Fields, False, out_ref, b''))))
                added.add((each.To, each.ReverseRelation))
            expect.append((out_ref, ABSENT))
            write.append((out_ref, _LAYOUT_VALUES.pack_per_edge(Stored_Edge_Value(each.To, each.Fields, False, reverse_ref, in_ref))))
            added.add((each.From, each.Relation))
            expect.append((in_ref, ABSENT))
            write.append((in_ref, _LAYOUT_VALUES.pack_per_edge(Stored_Edge_Value(each.From, each.Fields, False, out_ref, b''))))
            refs.append(out_ref)
        for key, (expected, revision) in guards.items():
            if revision == (1 << 64) - 1:
                return Refused(Refusal.TOO_LARGE, 'Graph adjacency revision is exhausted')
            expect.append((key, expected))
            write.append((key, bytes([LAYOUT_PER_EDGE]) + (revision + 1).to_bytes(8, 'big')))
        answer = self.store.batch(expect, write)
        if answer != Committed():
            return answer
        return refs

    def bind_types(self, types: Any) -> 'Graph_Store':
        self._types = types
        return self

    def list_sides(self, query: Graph_ListSidesQuery) -> Any:
        if query.OrderField:
            return self._list_ordered(query)
        return self._list_direction(query.From, query.Relation, DIRECTION_OUT, query.After, query.Limit, query.Descending)

    def _list_ordered(self, query: Graph_ListSidesQuery) -> Any:
        if self._types is None or query.After:
            return Refused(Refusal.MALFORMED, Bad.ORDER.summary())
        order = self._types.get_value_order(query.OrderField)
        if isinstance(order, Identifier_Error_InvalidBytes):
            return Refused(Refusal.MALFORMED, Bad.ORDER.summary())
        if hasattr(order, 'summary'):
            return Refused(Refusal.MALFORMED, order.summary())
        sides = self._list_direction(query.From, query.Relation, DIRECTION_OUT, b'', 0, False)
        if isinstance(sides, (Refused, Unavailable)):
            return sides
        key = text(query.OrderField)
        held: list[tuple[Graph_Side, bytes]] = []
        absent: list[Graph_Side] = []
        for each in sides:
            fields = _m_side.fields_map_or_refuse(each.Fields)
            if fields is None:
                return Refused(Refusal.MALFORMED, Bad.FIELDS.summary())
            if key in fields:
                held.append((each, json.dumps(fields[key], ensure_ascii=False, separators=(',', ':')).encode('utf-8')))
            else:
                absent.append(each)
        failure: list[Any] = []

        def compare(a: tuple[Graph_Side, bytes], b: tuple[Graph_Side, bytes]) -> int:
            sign = order.compare_values(a[1], b[1])
            if hasattr(sign, 'summary'):
                failure.append(sign)
                return 0
            return sign
        held.sort(key=functools.cmp_to_key(compare), reverse=query.Descending)
        if failure:
            return Refused(Refusal.MALFORMED, failure[0].summary())
        items = [each for each, _ in held] + absent
        return tuple(items[:query.Limit] if query.Limit else items)

    def _list_direction(self, frm: bytes, relation: bytes, direction: int, after: bytes, limit: int, descending: bool) -> Any:
        if limit < 0:
            return Refused(Refusal.MALFORMED, Bad.LIMIT.summary())
        page_limit = limit if limit else None
        held = self._read(self._layout_key(frm, relation))
        if isinstance(held, (Refused, Unavailable)):
            return held
        if isinstance(held, Absent):
            return ()
        layout = held.value[0]
        tags = []
        if direction in (DIRECTION_OUT, DIRECTION_EITHER):
            tags.append(_TAG_COMPACT if layout == LAYOUT_COMPACT else _TAG_PER_EDGE)
        if direction in (DIRECTION_IN, DIRECTION_EITHER):
            tags.append(_TAG_IN_COMPACT if layout == LAYOUT_COMPACT else _TAG_IN_PER_EDGE)
        items: list[Graph_Side] = []
        for tag in tags:
            if tag in (_TAG_COMPACT, _TAG_IN_COMPACT):
                part = self._list_compact(tag, frm, relation, after, None, descending)
            else:
                part = self._list_per_edge(tag, frm, relation, after, None, descending)
            if isinstance(part, (Refused, Unavailable)):
                return part
            items.extend(part)
        items.sort(key=lambda s: s.Ref, reverse=descending)
        if after:
            if descending:
                items = [each for each in items if each.Ref < after]
            else:
                items = [each for each in items if each.Ref > after]
        if page_limit is not None:
            items = items[:page_limit]
        return tuple(items)

    def _list_compact(self, tag: int, frm: bytes, relation: bytes, after: bytes, limit: int | None, descending: bool) -> Any:
        key = self._adj_key(tag, frm, relation)
        held = self._read(key)
        if isinstance(held, (Refused, Unavailable)):
            return held
        if isinstance(held, Absent):
            return ()
        sides = [each for each in _LAYOUT_VALUES.unpack_compact(held.value) if not each.ended]
        sides.sort(key=lambda s: s.slot, reverse=descending)
        items = [Graph_Side(self._side_ref(tag, frm, relation, each.slot), each.to, each.fields, held.token) for each in sides]
        if after:
            if descending:
                items = [each for each in items if each.Ref < after]
            else:
                items = [each for each in items if each.Ref > after]
        if limit is not None:
            items = items[:limit]
        return tuple(items)

    def _list_per_edge(self, tag: int, frm: bytes, relation: bytes, after: bytes, limit: int | None, descending: bool) -> Any:
        prefix = self._per_edge_prefix(tag, frm, relation)
        keys = self.store.list(from_=prefix, to=prefix + b'\xff' * 8, after=after or None, limit=None, descending=descending)
        if isinstance(keys, (Refused, Unavailable)):
            return keys
        if not keys:
            return ()
        found = self.store.get(keys)
        if isinstance(found, Refused):
            return found
        items: list[Graph_Side] = []
        for key, held in zip(keys, found):
            if isinstance(held, Unavailable):
                return held
            if isinstance(held, Absent):
                continue
            edge = _LAYOUT_VALUES.unpack_per_edge(held.value)
            if edge.ended:
                continue
            items.append(Graph_Side(key, edge.to, edge.fields, held.token))
            if limit is not None and len(items) >= limit:
                break
        return tuple(items)

    def count_sides(self, frm: bytes, relation: bytes) -> Any:
        listed = self.list_sides(Graph_ListSidesQuery(frm, relation, b'', 0, False))
        if isinstance(listed, (Refused, Unavailable)):
            return listed
        return len(listed)

    def get_side(self, query: Graph_GetSideQuery) -> Graph_GetSideAnswer:
        listed = self.list_sides(Graph_ListSidesQuery(query.From, query.Relation, b'', 0, False))
        if isinstance(listed, Refused):
            return Graph_GetSideAnswer(False, Err=listed)
        if isinstance(listed, Unavailable):
            return Graph_GetSideAnswer(False, Err=listed)
        for each in listed:
            if each.To == query.To:
                return Graph_GetSideAnswer(True, each.Ref, each.Fields, each.Token)
        return Graph_GetSideAnswer(False)

    def set_side_fields(self, ref: bytes, fields: bytes, expect: bytes) -> Any:
        return self._mutate_side(ref, fields, expect, end=False)

    def end_edge(self, ref: bytes, expect: bytes) -> Any:
        return self._mutate_side(ref, b'', expect, end=True)

    def _mutate_side(self, ref: bytes, fields: bytes, expect: bytes, end: bool) -> Any:
        parsed = self._parse_side_ref(ref)
        if parsed is None:
            return Refused(Refusal.MALFORMED, Bad.REF.summary())
        if not end and not isinstance(fields, bytes):
            return Refused(Refusal.MALFORMED, Bad.FIELDS.summary())
        tag = parsed[0]
        if tag in (_TAG_COMPACT, _TAG_IN_COMPACT):
            return self._mutate_compact(ref, fields, expect, end)
        return self._mutate_per_edge(ref, fields, expect, end)

    def _mutate_compact(self, ref: bytes, fields: bytes, expect: bytes, end: bool) -> Any:
        parsed = self._parse_side_ref(ref)
        assert parsed is not None
        tag, frm, relation, slot = parsed
        key = self._adj_key(tag, frm, relation)
        held = self._read(key)
        if isinstance(held, (Refused, Unavailable)):
            return held
        if isinstance(held, Absent):
            return Refused(Refusal.MALFORMED, Bad.REF.summary())
        sides = _LAYOUT_VALUES.unpack_compact(held.value)
        target = next((each for each in sides if each.slot == slot and not each.ended), None)
        if target is None:
            return Refused(Refusal.MALFORMED, Bad.REF.summary())
        if end:
            target.ended = True
        else:
            target.fields = fields
        expects = [(key, expect if expect else held.token)]
        writes = [(key, _LAYOUT_VALUES.pack_compact(sides))]
        for linked in (target.reverse_ref, target.inbound_ref):
            if not linked:
                continue
            err = self._append_compact_link(linked, fields, end, expects, writes)
            if err is not None:
                return err
        return self.store.batch(expects, writes)

    def _append_compact_link(self, ref: bytes, fields: bytes, end: bool, expects: list, writes: list) -> Any:
        parsed = self._parse_side_ref(ref)
        if parsed is None:
            return Refused(Refusal.MALFORMED, Bad.REF.summary())
        tag, frm, relation, slot = parsed
        key = self._adj_key(tag, frm, relation)
        for i, (at, data) in enumerate(writes):
            if at != key:
                continue
            sides = _LAYOUT_VALUES.unpack_compact(data)
            target = next((each for each in sides if each.slot == slot), None)
            if target is None:
                return Refused(Refusal.MALFORMED, Bad.REF.summary())
            if end:
                target.ended = True
            else:
                target.fields = fields
            writes[i] = (key, _LAYOUT_VALUES.pack_compact(sides))
            return None
        held = self._read(key)
        if isinstance(held, (Refused, Unavailable)):
            return held
        if isinstance(held, Absent):
            return Refused(Refusal.MALFORMED, Bad.REF.summary())
        sides = _LAYOUT_VALUES.unpack_compact(held.value)
        target = next((each for each in sides if each.slot == slot and not each.ended), None)
        if target is None:
            return Refused(Refusal.MALFORMED, Bad.REF.summary())
        if end:
            target.ended = True
        else:
            target.fields = fields
        expects.append((key, held.token))
        writes.append((key, _LAYOUT_VALUES.pack_compact(sides)))
        return None

    def _mutate_per_edge(self, ref: bytes, fields: bytes, expect: bytes, end: bool) -> Any:
        held = self._read(ref)
        if isinstance(held, (Refused, Unavailable)):
            return held
        if isinstance(held, Absent):
            return Refused(Refusal.MALFORMED, Bad.REF.summary())
        edge = _LAYOUT_VALUES.unpack_per_edge(held.value)
        if edge.ended:
            return Refused(Refusal.MALFORMED, Bad.REF.summary())
        new_fields = edge.fields if end else fields
        expects = [(ref, expect if expect else held.token)]
        writes = [(ref, _LAYOUT_VALUES.pack_per_edge(Stored_Edge_Value(edge.to, new_fields, end, edge.reverse_ref, edge.inbound_ref)))]
        for linked in (edge.reverse_ref, edge.inbound_ref):
            if not linked:
                continue
            rheld = self._read(linked)
            if isinstance(rheld, (Refused, Unavailable)):
                return rheld
            if isinstance(rheld, Absent):
                return Refused(Refusal.MALFORMED, Bad.REF.summary())
            redge = _LAYOUT_VALUES.unpack_per_edge(rheld.value)
            if redge.ended:
                return Refused(Refusal.MALFORMED, Bad.REF.summary())
            expects.append((linked, rheld.token))
            writes.append((linked, _LAYOUT_VALUES.pack_per_edge(Stored_Edge_Value(redge.to, new_fields if not end else redge.fields, end, redge.reverse_ref, redge.inbound_ref))))
        return self.store.batch(expects, writes)

    def match(self, pattern: Graph_Pattern) -> Any:
        if pattern.SlotCount < 1 or not pattern.Steps or not pattern.HasBound:
            return Refused(Refusal.MALFORMED, Bad.PATTERN.summary())
        if pattern.Limit < 0:
            return Refused(Refusal.MALFORMED, Bad.PATTERN.summary())
        limit = pattern.Limit if pattern.Limit else None
        seed = {pattern.BoundSlot: Graph_Binding(pattern.BoundSlot, pattern.BoundVertex)}
        rows: list[list[Graph_Binding]] = []
        err = self._match_steps(pattern.Steps, 0, seed, rows, limit)
        if err is not None:
            return err
        return rows

    def _match_steps(self, steps: Sequence[Graph_Pattern_Step], index: int, bound: dict[int, Graph_Binding], rows: list, limit: int | None) -> Any:
        if limit is not None and len(rows) >= limit:
            return None
        if index >= len(steps):
            rows.append([bound[i] for i in sorted(bound)])
            return None
        step = steps[index]
        if step.FromSlot not in bound:
            return Refused(Refusal.MALFORMED, Bad.PATTERN.summary())
        sides = self._expand_sides(bound[step.FromSlot].Vertex, step.Relation, step.Direction)
        if isinstance(sides, (Refused, Unavailable)):
            return sides
        passing = [each for each in sides if not step.RequireFieldPrefix or each.Fields.startswith(step.FieldPrefix)]
        if step.Absent:
            if passing:
                return None
            return self._match_steps(steps, index + 1, bound, rows, limit)
        for each in passing:
            nxt = dict(bound)
            nxt[step.ToSlot] = Graph_Binding(step.ToSlot, each.To, each.Ref, True)
            err = self._match_steps(steps, index + 1, nxt, rows, limit)
            if err is not None:
                return err
            if limit is not None and len(rows) >= limit:
                return None
        return None

    def _expand_sides(self, frm: bytes, relation: bytes, direction: int) -> Any:
        if direction not in (DIRECTION_OUT, DIRECTION_IN, DIRECTION_EITHER):
            return Refused(Refusal.MALFORMED, Bad.PATTERN.summary())
        return self._list_direction(frm, relation, direction, b'', 0, False)

    def path(self, query: Graph_Path_Query) -> Any:
        if query.MaxHops < query.MinHops or query.MinHops < 1:
            return Refused(Refusal.MALFORMED, Bad.PATTERN.summary())
        limit = query.Limit if query.Limit else None
        rows: list[list[Graph_Binding]] = []
        stack: list[tuple[bytes, list[Graph_Binding], set[bytes]]] = [(query.From, [Graph_Binding(0, query.From)], set())]
        while stack:
            if limit is not None and len(rows) >= limit:
                break
            vertex, trail, used_edges = stack.pop()
            hops = len([b for b in trail if b.HasSide])
            if hops >= query.MinHops:
                rows.append(list(trail))
                if limit is not None and len(rows) >= limit:
                    break
            if hops >= query.MaxHops:
                continue
            sides = self._expand_sides(vertex, query.Relation, query.Direction)
            if isinstance(sides, (Refused, Unavailable)):
                return sides
            seen_vertices = {b.Vertex for b in trail}
            for each in sides:
                if query.Mode == PATH_TRAIL and each.Ref in used_edges:
                    continue
                if query.Mode == PATH_ACYCLIC and each.To in seen_vertices:
                    continue
                nxt_edges = set(used_edges)
                nxt_edges.add(each.Ref)
                nxt_trail = list(trail) + [Graph_Binding(hops + 1, each.To, each.Ref, True)]
                stack.append((each.To, nxt_trail, nxt_edges))
        return rows

    def exists(self, pattern: Graph_Pattern) -> Any:
        limited = Graph_Pattern(pattern.SlotCount, pattern.Steps, pattern.BoundSlot, pattern.BoundVertex, pattern.HasBound, 1)
        rows = self.match(limited)
        if isinstance(rows, (Refused, Unavailable)):
            return rows
        return bool(rows)

    def expand(self, frm: bytes, relation: bytes, direction: int, limit: int) -> Any:
        sides = self._expand_sides(frm, relation, direction)
        if isinstance(sides, (Refused, Unavailable)):
            return sides
        rows = []
        for each in sides:
            rows.append([Graph_Binding(0, frm), Graph_Binding(1, each.To, each.Ref, True)])
            if limit and len(rows) >= limit:
                break
        return rows

    def reconcile_sides(self, change: Graph_ReconcileSides, *, participating: Callable[[tuple], Sequence[bytes]] | None=None) -> None:
        actor = participating or (lambda sides: [each.To for each in sides])
        wanted = tuple(change.WantedTos)
        for _ in range(ATTEMPTS):
            if self._reconcile_sides_once(change.From, change.Relation, change.ReverseRelation, wanted, actor):
                return
        raise Graph_Error_Changed()

    def _reconcile_sides_once(self, frm: bytes, relation: bytes, reverse: bytes, wanted: tuple[bytes, ...], actor: Callable[[tuple], Sequence[bytes]]) -> bool:
        sides = self.list_sides(Graph_ListSidesQuery(frm, relation))
        if isinstance(sides, (Refused, Unavailable)):
            raise Graph_Error_Refused(sides)
        sides = tuple(sides)
        active = list(actor(sides))
        deduped: list[bytes] = []
        for each in wanted:
            if each not in deduped:
                deduped.append(each)
        kept = [each for each in active if each in deduped]
        prefix = 0
        while prefix < len(kept) and prefix < len(deduped) and kept[prefix] == deduped[prefix]:
            prefix += 1
        steps: list[tuple[str, bytes]] = [('end', each) for each in kept[prefix:]]
        steps += [('end', each) for each in active if each not in deduped]
        steps += [('add', each) for each in deduped[prefix:]]
        if not steps:
            return True
        expected = [each.To for each in sides]
        current = sides
        for index, (kind, each) in enumerate(steps):
            if index:
                current = self.list_sides(Graph_ListSidesQuery(frm, relation))
                if isinstance(current, (Refused, Unavailable)):
                    raise Graph_Error_Refused(current)
                current = tuple(current)
                if [side.To for side in current] != expected:
                    return False
            if kind == 'add':
                expect = current[0].Token if current and self.layout == LAYOUT_COMPACT else b''
                answer = self.put_edge(Graph_PutEdge(self.layout, frm, relation, each, reverse, b'', expect))
                expected.append(each)
            else:
                match = next(side for side in current if side.To == each)
                expect = match.Token if self.layout == LAYOUT_PER_EDGE else current[0].Token
                answer = self.end_edge(match.Ref, expect)
                expected.remove(each)
            if isinstance(answer, Conflict):
                return False
            if isinstance(answer, (Refused, Unavailable)):
                raise Graph_Error_Refused(answer)
        return True

    def ensure_side(self, change: Graph_EnsureSide) -> None:
        fields = change.Fields if isinstance(change.Fields, bytes) else b''
        for _ in range(ATTEMPTS):
            sides = self.list_sides(Graph_ListSidesQuery(change.From, change.Relation))
            if isinstance(sides, (Refused, Unavailable)):
                raise Graph_Error_Refused(sides)
            sides = tuple(sides)
            held = next((each for each in sides if each.To == change.To), None)
            extras = [each for each in sides if each.To != change.To]
            if held is not None and not extras:
                if fields and held.Fields != fields:
                    answer = self.set_side_fields(held.Ref, fields, held.Token)
                    if isinstance(answer, Conflict):
                        continue
                    if isinstance(answer, (Refused, Unavailable)):
                        raise Graph_Error_Refused(answer)
                return
            conflict = False
            for extra in extras:
                expect = extra.Token if self.layout == LAYOUT_PER_EDGE else (sides[0].Token if sides else b'')
                answer = self.end_edge(extra.Ref, expect)
                if isinstance(answer, Conflict):
                    conflict = True
                    break
                if isinstance(answer, (Refused, Unavailable)):
                    raise Graph_Error_Refused(answer)
            if conflict:
                continue
            if held is not None:
                if not fields:
                    return
                answer = self.set_side_fields(held.Ref, fields, held.Token)
            else:
                expect = sides[0].Token if sides and self.layout == LAYOUT_COMPACT else b''
                answer = self.put_edge(Graph_PutEdge(self.layout, change.From, change.Relation, change.To, change.ReverseRelation, fields, expect))
            if isinstance(answer, Conflict):
                continue
            if isinstance(answer, (Refused, Unavailable)):
                raise Graph_Error_Refused(answer)
            return
        raise Graph_Error_Changed()
