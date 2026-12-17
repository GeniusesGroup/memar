#!/usr/bin/env python3
# For license and copyright information please see the LEGAL file in the code repository
"""Private persistence of Record parts over a provider's atomic snapshots."""
from __future__ import annotations

from dataclasses import dataclass
from enum import Enum
from hashlib import sha256
from typing import Any, Callable, Sequence


class Capability(Enum):
    ATOMIC_BATCH = 'atomic_batch'
    DURABLE = 'durable'
    SHARED_BETWEEN_PROCESSES = 'shared_between_processes'
    LEAVES_WORKING_TREE_UNTOUCHED = 'leaves_working_tree_untouched'
    REPLICATED = 'replicated'


class Refusal(Enum):
    MALFORMED = 'Malformed'
    TOO_LARGE = 'TooLarge'
    NOT_ATOMIC = 'NotAtomic'


@dataclass(frozen=True)
class Limits:
    writes_per_batch: int | None = None
    bytes_per_batch: int | None = None
    bytes_per_value: int | None = None


@dataclass(frozen=True)
class Parameters:
    address_length: int | None = None
    dense: bool = False
    value_length: int | None = None
    compare_and_write: bool = True


@dataclass(frozen=True)
class Absent:
    pass


ABSENT = Absent()


@dataclass(frozen=True)
class Found:
    value: bytes
    token: bytes


@dataclass(frozen=True)
class Committed:
    pass


@dataclass(frozen=True)
class Conflict:
    index: int


@dataclass(frozen=True)
class Refused:
    reason: Refusal
    detail: str = ''


@dataclass(frozen=True)
class Unavailable:
    reason: str


def token(value: bytes) -> bytes:
    return sha256(value).digest()


class Record_Entries:
    def __init__(self, engine: Any, is_key: Callable[[object], bool]) -> None:
        self._engine = engine
        self._is_key = is_key
        self.parameters = Parameters()
        declared = getattr(engine, 'capabilities', frozenset())
        self.capabilities = frozenset(cap for cap in Capability if cap.value in declared)
        self.limits = getattr(engine, 'limits', None) or Limits()

    def get(self, keys: Sequence[bytes]) -> list | Refused | Unavailable:
        if not all(self._is_key(key) for key in keys):
            return Refused(Refusal.MALFORMED, 'invalid Record part key')
        try:
            values = self._engine.snapshot().get(keys)
            return [ABSENT if value is None else Found(value, token(value)) for value in values]
        except Exception as error:
            return Unavailable(str(error))

    def list(self, from_: bytes | None=None, to: bytes | None=None, after: bytes | None=None,
             limit: int | None=None, descending: bool=False) -> tuple | Unavailable:
        try:
            keys = (key for key in self._engine.snapshot().keys()
                    if self._is_key(key) and (from_ is None or key >= from_)
                    and (to is None or key < to)
                    and (after is None or (key < after if descending else key > after)))
            ordered = sorted(keys, reverse=descending)
            return tuple(ordered if limit is None else ordered[:limit])
        except Exception as error:
            return Unavailable(str(error))

    def batch(self, expect: Sequence, write: Sequence) -> Committed | Conflict | Refused | Unavailable:
        if not all(self._is_key(key) for key, _ in (*expect, *write)):
            return Refused(Refusal.MALFORMED, 'invalid Record part key')
        try:
            for _ in range(128):
                snapshot = self._engine.snapshot()
                values = snapshot.get(tuple(key for key, _ in expect))
                for index, (value, (_, expected)) in enumerate(zip(values, expect)):
                    actual = ABSENT if value is None else token(value)
                    if actual != expected:
                        return Conflict(index)
                if self._engine.commit(snapshot, write):
                    return Committed()
            return Unavailable('Record commit exceeded its compare-and-write retry budget')
        except Exception as error:
            return Unavailable(str(error))

    def state(self) -> bytes:
        return self._engine.snapshot().revision

    def changes(self, since: bytes) -> Refused:
        return Refused(Refusal.MALFORMED, 'rebuild the derived Record index from a snapshot')

    def close(self) -> None:
        close = getattr(self._engine, 'close', None)
        if callable(close):
            close()
