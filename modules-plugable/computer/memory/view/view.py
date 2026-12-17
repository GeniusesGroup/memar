#!/usr/bin/env python3
# For license and copyright information please see the LEGAL file in the code repository
from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Callable, Iterable
from urllib.parse import urlsplit


@dataclass(frozen=True)
class View_Entry:
    uri_path: str
    content: bytes

    def __post_init__(self) -> None:
        path = self.uri_path
        if not isinstance(path, str) or not path or '\\' in path:
            raise ValueError('a View entry requires a relative URI path')
        parsed = urlsplit(path)
        if parsed.scheme or parsed.netloc or parsed.query or parsed.fragment or path.startswith('/'):
            raise ValueError('a View entry requires a relative URI path')
        if any(part in ('', '.', '..') for part in path.split('/')):
            raise ValueError('a View entry requires a relative URI path without traversal')
        if not isinstance(self.content, bytes):
            raise TypeError('a View entry requires complete content bytes')

    def GetURIPath(self) -> str:
        return self.uri_path

    def GetContent(self) -> bytes:
        return memoryview(self.content).tobytes()


@dataclass(frozen=True, init=False)
class View_Listing:
    entries: tuple[View_Entry, ...]

    def __init__(self, entries: Iterable[View_Entry] = ()) -> None:
        held = tuple(entries)
        if not all(isinstance(entry, View_Entry) for entry in held):
            raise TypeError('a View listing requires View entries')
        if len({entry.GetURIPath() for entry in held}) != len(held):
            raise ValueError('a View listing requires unique URI paths')
        object.__setattr__(self, 'entries', held)

    def GetEntry(self, position: int) -> View_Entry:
        if type(position) is not int or position < 0:
            raise IndexError(position)
        return self.entries[position]

    def GetCount(self) -> int:
        return len(self.entries)


class View_Presentation:
    def __init__(self, show: Callable[[Any], View_Listing]) -> None:
        self._show = show

    def Show(self, record: Any) -> View_Listing:
        if not callable(getattr(record, 'GetRecordIdentifier', None)) or not callable(getattr(record, 'GetRecordValue', None)):
            raise TypeError('a View presentation requires a complete Record')
        listing = self._show(record)
        if not isinstance(listing, View_Listing):
            raise TypeError('a View presentation must return a View listing')
        return listing
