#!/usr/bin/env python3
# For license and copyright information please see the LEGAL file in the code repository
from __future__ import annotations
import bisect
import re
from dataclasses import dataclass, field
from importlib import import_module
from typing import Any, Sequence
_m_store = import_module('modules-plugable.computer.memory.record._entries')
_m_errors = import_module('modules-plugable.computer.memory.record.errors.errors')
ABSENT = _m_store.ABSENT
Absent = _m_store.Absent
Found = _m_store.Found
Capability = _m_store.Capability
Limits = _m_store.Limits
Parameters = _m_store.Parameters
Refusal = _m_store.Refusal
Refused = _m_store.Refused
Unavailable = _m_store.Unavailable
Bad = _m_errors.Bad
NotLayable = _m_errors.NotLayable
ID_LENGTH = 16
INSTANT_LENGTH = 8
INSTANT_END = 1 << 8 * INSTANT_LENGTH
DOMAIN_KEY_MOST = 64
DOMAIN_KEY = re.compile('[a-z0-9]+(?:-[a-z0-9]+)*')
LABELS = 'labels'
_LABELS = LABELS.encode('ascii')

def is_id(value: object) -> bool:
    return isinstance(value, bytes) and len(value) == ID_LENGTH

def is_domain_key(name: object) -> bool:
    return isinstance(name, str) and len(name) <= DOMAIN_KEY_MOST and DOMAIN_KEY.fullmatch(name) is not None

def key(at: bytes, domain_key: str) -> bytes:
    return at + domain_key.encode('ascii')

def is_key(value: object) -> bool:
    if not isinstance(value, bytes) or not ID_LENGTH < len(value) <= ID_LENGTH + DOMAIN_KEY_MOST or not is_id(value[:ID_LENGTH]):
        return False
    try:
        return is_domain_key(value[ID_LENGTH:].decode('ascii'))
    except UnicodeDecodeError:
        return False

def instant(at: bytes) -> int:
    return int.from_bytes(at[:INSTANT_LENGTH], 'big')

def labels_value(ids: Sequence[bytes]) -> bytes:
    return b''.join(sorted(set(ids)))

def labels_of(value: bytes) -> tuple[bytes, ...] | None:
    if len(value) % ID_LENGTH:
        return None
    ids = tuple((value[i:i + ID_LENGTH] for i in range(0, len(value), ID_LENGTH)))
    if not all((is_id(each) for each in ids)) or any((one >= two for one, two in zip(ids, ids[1:]))):
        return None
    return ids

def layable(store: Any) -> bool:
    p = store.parameters
    return p.address_length is None and (not p.dense) and (p.value_length is None)

@dataclass(frozen=True)
class Needs:
    capabilities: frozenset = frozenset()
    limits: Limits = field(default_factory=Limits)

    def unmet(self, store: Any) -> list[str]:
        available = {getattr(each, 'value', each) for each in store.capabilities}
        required = {getattr(each, 'value', each) for each in self.capabilities}
        missing = [f'the capability `{each}`' for each in sorted(required - available)]
        for name in ('writes_per_batch', 'bytes_per_batch', 'bytes_per_value'):
            needed, declared = (getattr(self.limits, name), getattr(store.limits, name))
            if needed is not None and declared is not None and (declared < needed):
                missing.append(f'{name} of {needed} (it declares {declared})')
        return missing

def _page(order: Sequence[bytes], low: int, high: int, after: bytes | None, limit: int | None, descending: bool) -> tuple[bytes, ...]:
    if descending:
        if after is not None:
            high = min(high, bisect.bisect_left(order, after, low, max(low, high)))
        start = low if limit is None else max(low, high - limit)
        return tuple(reversed(order[start:high])) if start < high else ()
    if after is not None:
        low = max(low, bisect.bisect_right(order, after, low, max(low, high)))
    end = high if limit is None else min(high, low + limit)
    return tuple(order[low:end]) if low < end else ()

class _Index:

    def __init__(self, state: bytes) -> None:
        self.state = state
        self.ids: list[bytes] = []
        self.known: set[bytes] = set()
        self.labels: dict[bytes, frozenset[bytes]] = {}
        self.carrying: dict[bytes, set[bytes]] = {}

    def apply(self, keys: Sequence[bytes], labels: dict[bytes, bytes]) -> None:
        for each in keys:
            if each[ID_LENGTH:] == _LABELS:
                continue
            at = each[:ID_LENGTH]
            if at not in self.known:
                self.known.add(at)
                bisect.insort(self.ids, at)
        for at, value in labels.items():
            new, old = (frozenset(labels_of(value) or ()), self.labels.get(at, frozenset()))
            for label in old - new:
                self.carrying[label].discard(at)
            for label in new - old:
                self.carrying.setdefault(label, set()).add(at)
            self.labels[at] = new

class Record:

    def __init__(self, store: Any) -> None:
        if not layable(store):
            raise NotLayable(NotLayable().summary())
        self.store = store
        self.parameters = Parameters(compare_and_write=store.parameters.compare_and_write)
        self.limits = store.limits
        self.capabilities = store.capabilities
        self._index: _Index | None = None

    @classmethod
    def from_engine(cls, engine: Any, needs: Needs | None=None) -> Record:
        entries = _m_store.Record_Entries(engine, is_key)
        if Capability.ATOMIC_BATCH not in entries.capabilities:
            raise ValueError('Record persistence requires atomic writes')
        if needs is not None:
            missing = needs.unmet(entries)
            if missing:
                raise ValueError('Record persistence needs ' + '; '.join(missing))
        return cls(entries)

    def get(self, keys: Sequence[bytes]) -> Any:
        if not all((is_key(each) for each in keys)):
            return Refused(Refusal.MALFORMED, Bad.KEY.summary())
        return self.store.get(keys)

    def list(self, from_: bytes | None=None, to: bytes | None=None, after: bytes | None=None, limit: int | None=None, descending: bool=False) -> Any:
        return self.store.list(from_, to, after, limit, descending)

    def batch(self, expect: Sequence, write: Sequence) -> Any:
        expectations, writes = (list(expect), list(write))
        if not all((is_key(at) for at, _ in expectations + writes)):
            return Refused(Refusal.MALFORMED, Bad.KEY.summary())
        if any((at[ID_LENGTH:] == _LABELS and (not isinstance(data, bytes) or labels_of(data) is None) for at, data in writes)):
            return Refused(Refusal.MALFORMED, Bad.LABELS.summary())
        written_content_ids = {at[:ID_LENGTH] for at, _ in writes if at[ID_LENGTH:] != _LABELS}
        label_ids = {at[:ID_LENGTH] for at, _ in writes if at[ID_LENGTH:] == _LABELS}
        for at in label_ids - written_content_ids:
            upper_value = int.from_bytes(at, 'big') + 1
            upper = None if upper_value == 1 << (ID_LENGTH * 8) else upper_value.to_bytes(ID_LENGTH, 'big')
            listed = self.store.list(from_=at, to=upper)
            if not isinstance(listed, tuple):
                return listed
            content_keys = [each for each in listed if each[ID_LENGTH:] != _LABELS]
            if not content_keys:
                return Refused(Refusal.MALFORMED, 'a Record requires at least one present non-label part')
            found = self.store.get(content_keys)
            if isinstance(found, (Refused, Unavailable)):
                return found
            if any((isinstance(each, Unavailable) for each in found)):
                return next((each for each in found if isinstance(each, Unavailable)))
            if not any((isinstance(each, Found) for each in found)):
                return Refused(Refusal.MALFORMED, 'a Record requires at least one present non-label part')
        return self.store.batch(expectations, writes)

    def state(self) -> bytes:
        return self.store.state()

    def changes(self, since: bytes) -> Any:
        return self.store.changes(since)

    def stats(self) -> Any:
        return self.store.stats()

    def at_commit_point(self, hook: Any) -> None:
        raise NotImplementedError('the bound Record provider does not expose commit hooks')

    def drop_derived_structures(self) -> None:
        self._index = None

    def opener(self) -> Any:
        raise NotImplementedError('open a new Record through its bound provider')

    def close(self) -> None:
        close = getattr(self.store, 'close', None)
        if callable(close):
            close()

    def parts(self, ids: Sequence[bytes]) -> Any:
        if not all((is_id(at) for at in ids)):
            return Refused(Refusal.MALFORMED, Bad.ID.summary())
        while True:
            state = self.store.state()
            held: list[Any] = []
            for at in ids:
                upper_value = int.from_bytes(at, 'big') + 1
                upper = None if upper_value == 1 << (ID_LENGTH * 8) else upper_value.to_bytes(ID_LENGTH, 'big')
                listed = self.store.list(from_=at, to=upper)
                held.append(listed)
            flat = [each for listed in held if isinstance(listed, tuple) for each in listed]
            found = self.store.get(flat) if flat else []
            if self.store.state() != state:
                continue
            if isinstance(found, Unavailable):
                return [found] * len(ids)
            tokens = dict(zip(flat, found))
            answers: list[Any] = []
            for listed in held:
                if not isinstance(listed, tuple):
                    answers.append(listed)
                elif any((isinstance(tokens[each], Unavailable) for each in listed)):
                    answers.append(next((tokens[each] for each in listed if isinstance(tokens[each], Unavailable))))
                elif not any((each[ID_LENGTH:] != _LABELS and isinstance(tokens[each], Found) for each in listed)):
                    answers.append(ABSENT)
                else:
                    pairs = tuple(((each[ID_LENGTH:].decode('ascii'), tokens[each].token) for each in listed if isinstance(tokens[each], Found)))
                    answers.append(pairs)
            return answers

    def _current(self) -> Any:
        while True:
            state = self.store.state()
            if self._index is None:
                keys = self.store.list()
                if not isinstance(keys, tuple):
                    return keys
            else:
                if self._index.state == state:
                    return self._index
                keys = self.store.changes(self._index.state)
                if isinstance(keys, Refused):
                    self._index = None
                    continue
            wanted = [each for each in keys if each[ID_LENGTH:] == _LABELS]
            values = self.store.get(wanted) if wanted else []
            if self.store.state() != state:
                continue
            if isinstance(values, Unavailable) or any((isinstance(each, Unavailable) for each in values)):
                return values if isinstance(values, Unavailable) else next((each for each in values if isinstance(each, Unavailable)))
            index = self._index or _Index(state)
            index.apply(keys, {each[:ID_LENGTH]: value.value for each, value in zip(wanted, values) if not isinstance(value, Absent)})
            index.state = state
            self._index = index
            return index

    def _refused(self, from_: Any, to: Any, after: Any, limit: Any) -> Refused | None:
        bounds = [each for each in (from_, to) if each is not None]
        if not all((isinstance(each, int) and (not isinstance(each, bool)) and (0 <= each < INSTANT_END) for each in bounds)):
            return Refused(Refusal.MALFORMED, Bad.INSTANT.summary())
        if from_ is not None and to is not None and (from_ > to):
            return Refused(Refusal.MALFORMED, Bad.BOUNDS.summary())
        if limit is not None and (isinstance(limit, bool) or not isinstance(limit, int) or limit < 1):
            return Refused(Refusal.MALFORMED, Bad.LIMIT.summary())
        if after is not None and (not is_id(after)):
            return Refused(Refusal.MALFORMED, Bad.ID.summary())
        return None

    def _answer(self, order: Sequence[bytes], from_: int | None, to: int | None, after: bytes | None, limit: int | None, descending: bool) -> tuple[bytes, ...]:
        low_key = None if from_ is None else from_.to_bytes(INSTANT_LENGTH, 'big') + bytes(ID_LENGTH - INSTANT_LENGTH)
        high_key = None if to is None else to.to_bytes(INSTANT_LENGTH, 'big') + bytes([255]) * (ID_LENGTH - INSTANT_LENGTH)
        low = 0 if low_key is None else bisect.bisect_left(order, low_key)
        high = len(order) if high_key is None else bisect.bisect_right(order, high_key)
        return _page(order, low, max(low, high), after, limit, descending)

    def nodes(self, from_: int | None=None, to: int | None=None, after: bytes | None=None, limit: int | None=None, descending: bool=False) -> Any:
        refused = self._refused(from_, to, after, limit)
        if refused:
            return refused
        index = self._current()
        if not isinstance(index, _Index):
            return index
        return self._answer(index.ids, from_, to, after, limit, descending)

    def scan(self, all_of: Sequence[bytes], from_: int | None=None, to: int | None=None, after: bytes | None=None, limit: int | None=None, descending: bool=False) -> Any:
        if not all_of or not all((is_id(each) for each in all_of)):
            return Refused(Refusal.MALFORMED, Bad.ALL_OF.summary())
        refused = self._refused(from_, to, after, limit)
        if refused:
            return refused
        index = self._current()
        if not isinstance(index, _Index):
            return index
        sets = sorted((index.carrying.get(each, set()) for each in set(all_of)), key=len)
        matching = set(sets[0])
        for each in sets[1:]:
            matching.intersection_update(each)
        matching.intersection_update(index.known)
        return self._answer(sorted(matching), from_, to, after, limit, descending)

class RecordAdapter:

    def __init__(self, adapter: Any) -> None:
        self.adapter = adapter

    def open(self) -> Record:
        return Record(self.adapter.open())

    def opener(self) -> Any:
        return self.adapter.opener()
