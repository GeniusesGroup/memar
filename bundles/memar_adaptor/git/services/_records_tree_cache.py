#!/usr/bin/env python3
# For license and copyright information please see the LEGAL file in the code repository
from __future__ import annotations
from collections import OrderedDict
import os
from pathlib import Path
from threading import RLock
from typing import Callable

MAX_RECORDS_TREE_CACHE_BYTES = 16 * 1024 * 1024
_ENTRY_OVERHEAD_BYTES = 128

class RecordsTreeCache:

    def __init__(self, max_bytes: int=MAX_RECORDS_TREE_CACHE_BYTES) -> None:
        self.max_bytes = max(0, int(max_bytes))
        self._items: OrderedDict[str, tuple[dict[str, dict[str, str]], int, object]] = OrderedDict()
        self._bytes_held = 0
        self._lock = RLock()

    @staticmethod
    def repository_key(repository: str | Path) -> str:
        return os.path.normcase(str(Path(repository).resolve()))

    def get_or_load(self, repository: str | Path, loader: Callable[[], dict[str, dict[str, str]] | None]) -> dict[str, dict[str, str]] | None:
        key = self.repository_key(repository)
        with self._lock:
            cached = self._items.get(key)
            if cached is not None:
                self._items.move_to_end(key)
                return cached[0]
            tree = loader()
            if tree is None:
                return None
            weight = len(key.encode('utf-8')) + _ENTRY_OVERHEAD_BYTES
            for task_id, files in tree.items():
                weight += len(task_id.encode('utf-8')) + _ENTRY_OVERHEAD_BYTES
                for relative, blob_id in files.items():
                    weight += len(relative.encode('utf-8')) + len(blob_id.encode('ascii', 'replace')) + _ENTRY_OVERHEAD_BYTES
            if weight > self.max_bytes:
                return tree
            self._items[key] = (tree, weight, object())
            self._bytes_held += weight
            while self._bytes_held > self.max_bytes:
                _, (_, evicted_weight, _) = self._items.popitem(last=False)
                self._bytes_held -= evicted_weight
            return tree

    def resident_snapshot(self, repository: str | Path) -> object | None:
        key = self.repository_key(repository)
        with self._lock:
            cached = self._items.get(key)
            if cached is None:
                return None
            self._items.move_to_end(key)
            return cached[2]

    def apply_paths_if_current(self, repository: str | Path, snapshot: object, updates: dict[str, dict[str, str]], replacements: dict[str, list[str]]) -> bool:
        key = self.repository_key(repository)
        with self._lock:
            cached = self._items.get(key)
            if cached is None or cached[2] is not snapshot:
                return False
            tree = cached[0]
            weight = cached[1]
            for task_id, prefixes in replacements.items():
                current = tree.get(task_id)
                if current is None:
                    continue
                files = dict(current)
                for relative_prefix in prefixes:
                    prefix = relative_prefix.rstrip('/')
                    for relative in tuple(files):
                        if not prefix or relative == prefix or relative.startswith(prefix + '/'):
                            blob_id = files.pop(relative)
                            weight -= len(relative.encode('utf-8')) + len(blob_id.encode('ascii', 'replace')) + _ENTRY_OVERHEAD_BYTES
                if not files:
                    tree.pop(task_id, None)
                    weight -= len(task_id.encode('utf-8')) + _ENTRY_OVERHEAD_BYTES
                else:
                    tree[task_id] = files
            for task_id, files in updates.items():
                current = tree.get(task_id)
                updated = dict(current) if current is not None else {}
                if current is None:
                    weight += len(task_id.encode('utf-8')) + _ENTRY_OVERHEAD_BYTES
                for relative, blob_id in files.items():
                    old_blob = updated.get(relative)
                    if old_blob is not None:
                        weight -= len(relative.encode('utf-8')) + len(old_blob.encode('ascii', 'replace')) + _ENTRY_OVERHEAD_BYTES
                    updated[relative] = blob_id
                    weight += len(relative.encode('utf-8')) + len(blob_id.encode('ascii', 'replace')) + _ENTRY_OVERHEAD_BYTES
                tree[task_id] = updated
            self._bytes_held -= cached[1]
            if weight > self.max_bytes:
                self._items.pop(key, None)
                return False
            self._items[key] = (tree, weight, object())
            self._bytes_held += weight
            while self._bytes_held > self.max_bytes:
                _, (_, evicted_weight, _) = self._items.popitem(last=False)
                self._bytes_held -= evicted_weight
            return key in self._items

    def invalidate(self, repository: str | Path) -> None:
        key = self.repository_key(repository)
        with self._lock:
            cached = self._items.pop(key, None)
            if cached is not None:
                self._bytes_held -= cached[1]

records_tree_cache = RecordsTreeCache()
