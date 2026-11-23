#!/usr/bin/env python3
# For license and copyright information please see the LEGAL file in the code repository
from __future__ import annotations
from collections import OrderedDict
import os
from pathlib import Path
import struct
import threading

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
        self.entries: OrderedDict[str, tuple[tuple[int, int, int, int, int], bytes, int]] = OrderedDict()
        self.size_bytes = 0
        self._lock = threading.RLock()
        self._watchers: dict[str, _Windows_Directory_Watcher] = {}

    def _key(self, path: Path) -> str:
        return os.path.normcase(os.path.abspath(os.fspath(path)))

    def _entry_key(self, path: Path) -> str:
        """Identify the file object, so hard-link names share one entry."""
        held = path.stat()
        return f'{held.st_dev}:{held.st_ino}'

    def _signature(self, path: Path) -> tuple[int, int, int, int, int]:
        held = path.stat()
        return (held.st_dev, held.st_ino, held.st_size, held.st_mtime_ns, held.st_ctime_ns)

    def _discard(self, key: str) -> None:
        found = self.entries.pop(key, None)
        if found is not None:
            self.size_bytes -= found[2]

    def _watch(self, root: Path) -> bool:
        if os.name != 'nt':
            return True
        try:
            root = root.resolve()
        except OSError:
            return False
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
            self._watchers[key] = _Windows_Directory_Watcher(root, self.invalidate, self.invalidate_all)
        return True

    def _admit(self, key: str, path: Path, data: bytes, signature: tuple[int, int, int, int, int]) -> None:
        weight = len(data) + len(key.encode('utf-8')) + _ENTRY_OVERHEAD_BYTES
        if weight > self.max_bytes:
            return
        try:
            if self._signature(path) != signature or len(data) != signature[2]:
                return
        except OSError:
            return
        self._discard(key)
        self.entries[key] = (signature, data, weight)
        self.size_bytes += weight
        while self.size_bytes > self.max_bytes:
            oldest = next(iter(self.entries))
            self._discard(oldest)

    def read(self, path: Path, watch_root: Path | None = None) -> bytes:
        path = Path(path)
        watched = self._watch(watch_root or path.parent)
        key = self._entry_key(path)
        signature = self._signature(path)
        with self._lock:
            found = self.entries.get(key)
            if found is not None and found[0] == signature:
                self.entries.move_to_end(key)
                return found[1]
            self._discard(key)
        data = path.read_bytes()
        if watched:
            with self._lock:
                self._admit(key, path, data, signature)
        return data

    def read_fresh(self, path: Path, watch_root: Path | None = None) -> bytes:
        path = Path(path)
        watched = self._watch(watch_root or path.parent)
        self.invalidate(path)
        signature = self._signature(path)
        key = self._entry_key(path)
        data = path.read_bytes()
        if watched:
            with self._lock:
                self._admit(key, path, data, signature)
        return data

    def store(self, path: Path, data: bytes, expected_signature: tuple[int, int, int, int, int]) -> None:
        path = Path(path)
        raw = bytes(data)
        try:
            current = self._signature(path)
        except OSError:
            self.invalidate(path)
            return
        key = self._entry_key(path)
        # Rename can change ctime on some hosts; compare the stable identity/content
        # tuple captured from the temporary file, then store using the current signature.
        if current[:4] != expected_signature[:4] or len(raw) != expected_signature[2]:
            self.invalidate(path)
            return
        with self._lock:
            self._discard(key)
            self._admit(key, path, raw, current)

    def invalidate(self, path: Path) -> None:
        path = Path(path)
        if path.is_dir():
            # Entry keys are file-object identities, so a directory event has
            # no pathname prefix to match.  Clearing is conservative and keeps
            # descendants coherent after a directory rename or removal.
            self.invalidate_all()
            return
        try:
            key = self._entry_key(path)
        except OSError:
            # A delete or rename may be reported after the name disappeared.
            # Without the object identity, retaining any entry could return
            # stale bytes, so clear the bounded cache conservatively.
            self.invalidate_all()
            return
        with self._lock:
            self._discard(key)

    def invalidate_all(self) -> None:
        with self._lock:
            self.entries.clear()
            self.size_bytes = 0

file_content_cache = File_Content_Cache()
