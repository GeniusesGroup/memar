#!/usr/bin/env python3
# For license and copyright information please see the LEGAL file in the code repository
"""Private persistence of one Graph or its catalog, using an atomic snapshot engine."""
from __future__ import annotations

from dataclasses import dataclass
from enum import Enum
from hashlib import sha256
from typing import Any, Callable, Sequence


class Refusal(Enum):
    MALFORMED = 'Malformed'
    TOO_LARGE = 'TooLarge'
    NOT_ATOMIC = 'NotAtomic'


@dataclass(frozen=True)
class Parameters:
    address_length: int | None = None
    dense: bool = False
    value_length: int | None = None
    compare_and_write: bool = True


@dataclass(frozen=True)
class Limits:
    writes_per_batch: int | None = None
    bytes_per_batch: int | None = None
    bytes_per_value: int | None = None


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


class Graph_Entries:
    """Restrict physical entries to the bound Graph or catalog namespace."""

    def __init__(self, engine: Any, prefix: bytes, accepts: Callable[[bytes], bool] | None=None) -> None:
        if 'atomic_batch' not in getattr(engine, 'capabilities', ()):
            raise ValueError('Graph persistence requires atomic writes')
        self._engine = engine
        self._prefix = prefix
        self._accepts = accepts or (lambda key: key.startswith(prefix))
        self.parameters = Parameters()
        self.limits = getattr(engine, 'limits', None) or Limits()
        self.capabilities = getattr(engine, 'capabilities', frozenset())

    def get(self, addresses: Sequence[bytes]) -> list | Refused | Unavailable:
        if any(not self._accepts(address) for address in addresses):
            return Refused(Refusal.MALFORMED, 'address is outside the bound Graph namespace')
        try:
            values = self._engine.snapshot().get(addresses)
            return [ABSENT if value is None else Found(value, token(value)) for value in values]
        except Exception as error:
            return Unavailable(str(error))

    def list(self, from_: bytes | None=None, to: bytes | None=None, after: bytes | None=None,
             limit: int | None=None, descending: bool=False) -> tuple | Refused | Unavailable:
        try:
            keys = (key for key in self._engine.snapshot().keys()
                    if self._accepts(key) and (from_ is None or key >= from_)
                    and (to is None or key < to)
                    and (after is None or (key < after if descending else key > after)))
            ordered = sorted(keys, reverse=descending)
            return tuple(ordered if limit is None else ordered[:limit])
        except Exception as error:
            return Unavailable(str(error))

    def batch(self, expect: Sequence, write: Sequence) -> Committed | Conflict | Refused | Unavailable:
        if any(not self._accepts(address) for address, _ in (*expect, *write)):
            return Refused(Refusal.MALFORMED, 'address is outside the bound Graph namespace')
        try:
            for _ in range(128):
                snapshot = self._engine.snapshot()
                values = snapshot.get(tuple(address for address, _ in expect))
                for index, (value, (_, expected)) in enumerate(zip(values, expect)):
                    actual = ABSENT if value is None else token(value)
                    if actual != expected:
                        return Conflict(index)
                if self._engine.commit(snapshot, write):
                    return Committed()
            return Unavailable('Graph commit exceeded its compare-and-write retry budget')
        except Exception as error:
            return Unavailable(str(error))

    def close(self) -> None:
        close = getattr(self._engine, 'close', None)
        if callable(close):
            close()

    def state(self) -> bytes:
        return self._engine.snapshot().revision

    def changes(self, since: bytes) -> Refused:
        return Refused(Refusal.MALFORMED, 'rebuild derived Graph structures from a snapshot')

    def drop_derived_structures(self) -> None:
        pass

    def at_commit_point(self, hook: Any) -> None:
        raise NotImplementedError('the bound Graph provider does not expose commit hooks')

    def opener(self) -> Any:
        raise NotImplementedError('open a new Graph through its bound provider')
