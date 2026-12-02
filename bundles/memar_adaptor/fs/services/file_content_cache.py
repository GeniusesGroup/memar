#!/usr/bin/env python3
# For license and copyright information please see the LEGAL file in the code repository
from __future__ import annotations
from collections import OrderedDict
import os
from pathlib import Path
import struct
import threading
from typing import Callable

MAX_FILE_CONTENT_CACHE_BYTES = 128 * 1024 * 1024
MAX_FILE_CACHE_WATCH_ROOTS = 8
_ENTRY_OVERHEAD_BYTES = 128

class _Windows_Directory_Watcher:

    def __init__(self, root: Path, changed, overflow) -> None:
        self.root = root
        self.changed = changed
        self.overflow = overflow
        self.thread = threading.Thread(target=self._watch, name='memar-fs-cache-watch', daemon=True)
        self.thread.start()

    def _watch(self) -> None:
        import ctypes
        from ctypes import wintypes
        kernel = ctypes.WinDLL('kernel32', use_last_error=True)
        create = kernel.CreateFileW
        create.argtypes = (wintypes.LPCWSTR, wintypes.DWORD, wintypes.DWORD, wintypes.LPVOID, wintypes.DWORD, wintypes.DWORD, wintypes.HANDLE)
        create.restype = wintypes.HANDLE
        read = kernel.ReadDirectoryChangesW
        read.argtypes = (wintypes.HANDLE, wintypes.LPVOID, wintypes.DWORD, wintypes.BOOL, wintypes.DWORD, ctypes.POINTER(wintypes.DWORD), wintypes.LPVOID, wintypes.LPVOID)
        read.restype = wintypes.BOOL
        close = kernel.CloseHandle
        close.argtypes = (wintypes.HANDLE,)
        close.restype = wintypes.BOOL
        handle = create(str(self.root), 0x0001, 0x00000001 | 0x00000002 | 0x00000004, None, 3, 0x02000000, None)
        invalid = ctypes.c_void_p(-1).value
        if handle == invalid:
            self.overflow()
            return
        buffer = ctypes.create_string_buffer(32 * 1024)
        try:
            while True:
                count = wintypes.DWORD()
                ok = read(handle, buffer, len(buffer), True, 0x00000001 | 0x00000002 | 0x00000008 | 0x00000010 | 0x00000040, ctypes.byref(count), None, None)
                if not ok:
                    self.overflow()
                    return
                if count.value == 0:
                    self.overflow()
                    continue
                self._deliver(buffer.raw[:count.value])
        finally:
            close(handle)

    def _deliver(self, raw: bytes) -> None:
        offset = 0
        while offset < len(raw):
            if len(raw) - offset < 12:
                self.overflow()
                return
            next_offset, _action, name_length = struct.unpack_from('<III', raw, offset)
            end = offset + 12 + name_length
            if name_length % 2 or end > len(raw):
                self.overflow()
                return
            try:
                relative = raw[offset + 12:end].decode('utf-16-le')
            except UnicodeDecodeError:
                self.overflow()
                return
            self.changed(self.root / relative)
            if next_offset == 0:
                return
            if next_offset < 12 or offset + next_offset > len(raw):
                self.overflow()
                return
            offset += next_offset

class File_Content_Cache:

    def __init__(self, max_bytes: int = MAX_FILE_CONTENT_CACHE_BYTES) -> None:
        self.max_bytes = max(0, int(max_bytes))
        self.entries: OrderedDict[tuple[str, str], tuple[tuple[int, int, int, int, int], bytes, int]] = OrderedDict()
        self.size_bytes = 0
        self._lock = threading.RLock()
        self._watchers: dict[tuple[str, str], _Windows_Directory_Watcher] = {}
        self._path_index: dict[str, set[tuple[str, str]]] = {}
        self._identity_index: dict[tuple[int, int], set[tuple[str, str]]] = {}

    def _key(self, path: Path, watch_root: Path | None = None) -> tuple[str, str]:
        root = watch_root if watch_root is not None else path.parent
        return (os.path.normcase(os.path.abspath(os.fspath(root))), os.path.normcase(os.path.abspath(os.fspath(path))))

    def _signature(self, path: Path) -> tuple[int, int, int, int, int]:
        held = path.stat()
        return (held.st_dev, held.st_ino, held.st_size, held.st_mtime_ns, held.st_ctime_ns)

    def _discard(self, key: tuple[str, str]) -> None:
        found = self.entries.pop(key, None)
        if found is not None:
            self.size_bytes -= found[2]
            path_keys = self._path_index.get(key[1])
            if path_keys is not None:
                path_keys.discard(key)
                if not path_keys:
                    self._path_index.pop(key[1], None)
            identity_keys = self._identity_index.get(found[0][:2])
            if identity_keys is not None:
                identity_keys.discard(key)
                if not identity_keys:
                    self._identity_index.pop(found[0][:2], None)

    def _watch(self, root: Path) -> bool:
        if os.name != 'nt':
            return False
        root = Path(os.path.abspath(os.fspath(root)))
        key = self._key(root)
        with self._lock:
            watcher = self._watchers.get(key)
            if watcher is not None and watcher.thread.is_alive():
                return True
            if watcher is not None:
                self._watchers.pop(key, None)
                self.invalidate_all()
            if len(self._watchers) >= MAX_FILE_CACHE_WATCH_ROOTS:
                self.invalidate_all()
                return False
            self._watchers[key] = _Windows_Directory_Watcher(root, self._changed, self.invalidate_all)
        return True

    def _admit(self, key: tuple[str, str], path: Path, data: bytes, signature: tuple[int, int, int, int, int]) -> None:
        weight = len(data) + sum(len(part.encode('utf-8')) for part in key) + _ENTRY_OVERHEAD_BYTES
        if weight > self.max_bytes:
            return
        try:
            if self._signature(path) != signature or len(data) != signature[2]:
                return
        except OSError:
            return
        self._discard(key)
        self.entries[key] = (signature, data, weight)
        self._path_index.setdefault(key[1], set()).add(key)
        self._identity_index.setdefault(signature[:2], set()).add(key)
        self.size_bytes += weight
        while self.size_bytes > self.max_bytes:
            oldest = next(iter(self.entries))
            self._discard(oldest)

    def read(self, path: Path, watch_root: Path | None = None, validate: Callable[[], object] | None = None) -> bytes:
        path = Path(path)
        watched = self._watch(watch_root or path.parent)
        key = self._key(path, watch_root)
        if watched:
            with self._lock:
                found = self.entries.get(key)
                if found is not None:
                    self.entries.move_to_end(key)
                    return found[1]
        if validate is not None:
            validate()
        signature = self._signature(path) if watched else None
        data = path.read_bytes()
        if watched and signature is not None:
            with self._lock:
                self._admit(key, path, data, signature)
        return data

    def read_fresh(self, path: Path, watch_root: Path | None = None) -> bytes:
        path = Path(path)
        watched = self._watch(watch_root or path.parent)
        self.invalidate(path)
        signature = self._signature(path) if watched else None
        key = self._key(path, watch_root)
        data = path.read_bytes()
        if watched and signature is not None:
            with self._lock:
                self._admit(key, path, data, signature)
        return data

    def store(self, path: Path, data: bytes, expected_signature: tuple[int, int, int, int, int], watch_root: Path | None = None) -> None:
        path = Path(path)
        if not self._watch(watch_root or path.parent):
            return
        raw = bytes(data)
        try:
            current = self._signature(path)
        except OSError:
            self.invalidate(path)
            return
        key = self._key(path, watch_root)
        # Rename can change ctime on some hosts; compare the stable identity/content
        # tuple captured from the temporary file, then store using the current signature.
        if current[:4] != expected_signature[:4] or len(raw) != expected_signature[2]:
            self.invalidate(path)
            return
        with self._lock:
            self._discard(key)
            self._admit(key, path, raw, current)

    def append(self, path: Path, data: bytes, watch_root: Path, write: Callable[[], None]) -> None:
        """Append bytes and update only a matching resident entry, without reading the file back."""
        path = Path(path)
        watched = self._watch(watch_root)
        raw = bytes(data)
        with self._lock:
            try:
                before = self._signature(path)
            except OSError:
                before = None
            aliases = []
            if watched and before is not None:
                aliases = [
                    (entry_key, self.entries[entry_key])
                    for entry_key in self._identity_index.get(before[:2], ())
                    if entry_key in self.entries and self.entries[entry_key][0] == before
                ]
            cached_bytes = aliases[0][1][1] if aliases and all(item[1][1] == aliases[0][1][1] for item in aliases) else None
            try:
                write()
            except BaseException:
                self.invalidate(path)
                raise
            if cached_bytes is None or before is None:
                self.invalidate(path)
                return
            try:
                after = self._signature(path)
            except OSError:
                self.invalidate(path)
                return
            if after[:2] != before[:2] or after[2] != before[2] + len(raw):
                self.invalidate(path)
                return
            for entry_key, _ in aliases:
                self._discard(entry_key)
                self._admit(entry_key, Path(entry_key[1]), cached_bytes + raw, after)

    def _changed(self, path: Path) -> None:
        """Keep a coherent adapter-written entry when its signature matches the changed file."""
        path = Path(path)
        path_key = os.path.normcase(os.path.abspath(os.fspath(path)))
        try:
            current = self._signature(path)
        except OSError:
            self.invalidate(path)
            return
        with self._lock:
            keys = self._path_index.get(path_key, ())
            if any((found := self.entries.get(key)) is not None and found[0] == current for key in keys):
                return
        self.invalidate(path)

    def invalidate(self, path: Path) -> None:
        path = Path(path)
        path_key = os.path.normcase(os.path.abspath(os.fspath(path)))
        prefix = path_key.rstrip(os.sep) + os.sep
        identities: set[tuple[int, int]] = set()
        try:
            signature = self._signature(path)
            identities.add(signature[:2])
        except OSError:
            pass
        with self._lock:
            affected: set[tuple[str, str]] = set(self._path_index.get(path_key, ()))
            if not path.is_file():
                for cached_path, keys in tuple(self._path_index.items()):
                    if cached_path.startswith(prefix):
                        affected.update(keys)
            for entry_key in affected:
                found = self.entries.get(entry_key)
                if found is not None:
                    identities.add(found[0][:2])
            for identity in identities:
                affected.update(self._identity_index.get(identity, ()))
            for entry_key in affected:
                self._discard(entry_key)

    def invalidate_all(self) -> None:
        with self._lock:
            self.entries.clear()
            self.size_bytes = 0
            self._path_index.clear()
            self._identity_index.clear()

file_content_cache = File_Content_Cache()
