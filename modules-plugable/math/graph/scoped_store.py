# For license and copyright information please see the LEGAL file in the code repository
from __future__ import annotations
from typing import Any, Sequence
from importlib import import_module

graph_address_prefix = import_module('modules-plugable.math.graph.address').graph_address_prefix


def _prefix_successor(prefix: bytes) -> bytes:
    value = bytearray(prefix)
    for index in range(len(value) - 1, -1, -1):
        if value[index] != 0xff:
            value[index] += 1
            return bytes(value[:index + 1])
    raise ValueError('address prefix has no finite upper bound')


class Graph_Address_Store:
    """Scopes one Store address space to one Graph_Identifier."""

    def __init__(self, store: Any, identifier: Any) -> None:
        self.store = store
        self.prefix = graph_address_prefix(identifier)
        self.upper = _prefix_successor(self.prefix)
        self.parameters = store.parameters
        self.limits = store.limits
        self.capabilities = store.capabilities

    def _address(self, local: bytes) -> bytes:
        if type(local) is not bytes:
            raise TypeError('graph-local address must be bytes')
        return self.prefix + local

    def get(self, addresses: Sequence[bytes]) -> Any:
        return self.store.get([self._address(address) for address in addresses])

    def list(self, from_: bytes | None=None, to: bytes | None=None, after: bytes | None=None, limit: int | None=None, descending: bool=False) -> Any:
        lower = self.prefix if from_ is None else self._address(from_)
        upper = self.upper if to is None else self._address(to)
        cursor = None if after is None else self._address(after)
        answer = self.store.list(lower, upper, cursor, limit, descending)
        if not isinstance(answer, tuple):
            return answer
        return tuple(address[len(self.prefix):] for address in answer if address.startswith(self.prefix))

    def batch(self, expect: Sequence, write: Sequence) -> Any:
        scoped_expect = [(self._address(address), value) for address, value in expect]
        scoped_write = [(self._address(address), value) for address, value in write]
        return self.store.batch(scoped_expect, scoped_write)

    def state(self) -> bytes:
        return self.store.state()

    def changes(self, since: bytes) -> Any:
        answer = self.store.changes(since)
        if not isinstance(answer, tuple):
            return answer
        return tuple(address[len(self.prefix):] for address in answer if address.startswith(self.prefix))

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
