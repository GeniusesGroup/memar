#!/usr/bin/env python3
# For license and copyright information please see the LEGAL file in the code repository
from __future__ import annotations
from collections import OrderedDict
import os
from pathlib import Path
from threading import RLock
from typing import Callable, Iterable
MAX_BLOB_CACHE_BYTES = 128 * 1024 * 1024

class BlobContentCache:

    def __init__(self, max_bytes: int=MAX_BLOB_CACHE_BYTES) -> None:
        if max_bytes < 0:
            raise ValueError('max_bytes must not be negative')
        self.max_bytes = max_bytes
        self._items: OrderedDict[tuple[str, str], tuple[bytes, int]] = OrderedDict()
        self._bytes_held = 0
        self._lock = RLock()

    @property
    def bytes_held(self) -> int:
        with self._lock:
            return self._bytes_held

    @staticmethod
    def repository_key(repository: str | Path) -> str:
        return os.path.normcase(str(Path(repository).resolve()))

    def get(self, repository: str | Path, blob_id: str) -> bytes | None:
        key = (self.repository_key(repository), blob_id)
        with self._lock:
            entry = self._items.get(key)
            if entry is not None:
                self._items.move_to_end(key)
                return entry[0]
            return None

    def put(self, repository: str | Path, blob_id: str, data: bytes) -> None:
        if len(data) > self.max_bytes:
            return
        repository_key = self.repository_key(repository)
        key = (repository_key, blob_id)
        weight = len(data) + len(repository_key.encode('utf-8')) + len(blob_id.encode('ascii', 'replace')) + 128
        if weight > self.max_bytes:
            return
        with self._lock:
            old = self._items.pop(key, None)
            if old is not None:
                self._bytes_held -= old[1]
            self._items[key] = (data, weight)
            self._bytes_held += weight
            while self._bytes_held > self.max_bytes:
                _, (_, evicted_weight) = self._items.popitem(last=False)
                self._bytes_held -= evicted_weight

    def read(self, repository: str | Path, blob_ids: Iterable[str], loader: Callable[[list[str]], dict[str, bytes]]) -> dict[str, bytes]:
        unique = list(dict.fromkeys(blob_ids))
        found: dict[str, bytes] = {}
        missing: list[str] = []
        for blob_id in unique:
            data = self.get(repository, blob_id)
            if data is None:
                missing.append(blob_id)
            else:
                found[blob_id] = data
        if missing:
            loaded = loader(missing)
            for blob_id in missing:
                data = loaded.get(blob_id)
                if data is not None:
                    found[blob_id] = data
                    self.put(repository, blob_id, data)
        return found

blob_content_cache = BlobContentCache()
