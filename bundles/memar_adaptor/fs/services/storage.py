#!/usr/bin/env python3
# For license and copyright information please see the LEGAL file in the code repository
from __future__ import annotations
import os
import threading
import time
from pathlib import Path, PureWindowsPath
from typing import Iterator, NewType
from .file_content_cache import File_Content_Cache, file_content_cache

def _child_name(name: str) -> str:
    name = str(name)
    if not name or name in {'.', '..'} or '/' in name or '\x00' in name:
        raise ValueError('a File_Name must be one nonempty path segment')
    if os.name == 'nt' and (PureWindowsPath(name).drive or PureWindowsPath(name).root):
        raise ValueError('the host cannot represent this File_Name as one path segment')
    return name

def _host_segment(name: str) -> str:
    if os.name != 'nt':
        return name
    # Backslash is a URI character, but Windows reserves it as a path separator.
    # Escape it reversibly and escape percent first to keep the mapping one-to-one.
    return name.replace('%', '%25').replace('\\', '%5C')

def _uri_segment(name: str) -> str:
    if os.name != 'nt':
        return name
    return name.replace('%5C', '\\').replace('%25', '%')

def _relative_path_parts(uri_path: 'URI_Path') -> tuple[str, ...]:
    raw = str(uri_path)
    if raw.startswith('/'):
        raise ValueError('URI_Path must be relative to its Directory')
    if os.name == 'nt' and (PureWindowsPath(raw).drive or PureWindowsPath(raw).root):
        raise ValueError('URI_Path must use relative forward-slash segments')
    parts: list[str] = []
    for segment in raw.split('/'):
        if segment in {'', '.'}:
            continue
        if segment == '..':
            if not parts:
                raise ValueError('URI_Path escapes its Directory')
            parts.pop()
            continue
        parts.append(_child_name(segment))
    return tuple(parts)

def _contained_path(root: Path, candidate: Path) -> Path:
    resolved_root = Path(root).resolve(strict=False)
    resolved_candidate = Path(candidate).resolve(strict=False)
    try:
        resolved_candidate.relative_to(resolved_root)
    except ValueError:
        raise ValueError('path resolves outside its Directory') from None
    return Path(candidate)

def _lexically_contained_path(root: Path, candidate: Path) -> Path:
    normalized_root = Path(os.path.abspath(os.fspath(root)))
    normalized_candidate = Path(os.path.abspath(os.fspath(candidate)))
    try:
        normalized_candidate.relative_to(normalized_root)
    except ValueError:
        raise ValueError('path resolves outside its Directory') from None
    return Path(candidate)

class URI_Path(str):

    def as_posix(self) -> str:
        return str(self)

    def summary(self) -> str:
        return 'A URI path'

Host_Path = NewType('Host_Path', Path)

def host_path_at(root: Path | str, uri_path: URI_Path) -> Host_Path:
    """Resolve a relative URI_Path beneath ROOT and return its typed host path."""
    base = Path(root).resolve(strict=False)
    parts = _relative_path_parts(uri_path)
    candidate = base.joinpath(*(_host_segment(part) for part in parts))
    return Host_Path(_contained_path(base, candidate))

class Storage_File:

    def __init__(self, path: Path, cache: File_Content_Cache = file_content_cache, watch_root: Path | None = None) -> None:
        self._path = Path(path)
        self._cache = cache
        self._watch_root = Path(watch_root) if watch_root is not None else self._path.parent

    def resource_key(self) -> str:
        return os.path.normcase(os.path.abspath(os.fspath(self._path)))

    def lock(self, wait_at_most: float = 60.0) -> 'Storage_Lock':
        _contained_path(self._watch_root, self._path)
        return Storage_Lock(self._path, wait_at_most)

    def exists(self) -> bool:
        _contained_path(self._watch_root, self._path)
        return self._path.is_file()

    def get_file_data(self) -> bytes:
        _lexically_contained_path(self._watch_root, self._path)
        return self._cache.read(self._path, self._watch_root, lambda: _contained_path(self._watch_root, self._path))

    def get_fresh_file_data(self) -> bytes:
        _contained_path(self._watch_root, self._path)
        return self._cache.read_fresh(self._path, self._watch_root)

    def replace_bytes(self, data: bytes) -> None:
        _contained_path(self._watch_root, self._path)
        self._path.parent.mkdir(parents=True, exist_ok=True)
        temporary = self._path.with_name(self._path.name + '.tmp-' + os.urandom(4).hex())
        temporary.write_bytes(data)
        expected_signature = self._cache._signature(temporary)
        last: OSError | None = None
        for _ in range(20):
            try:
                _contained_path(self._watch_root, self._path)
                os.replace(str(temporary), str(self._path))
                self._cache.store(self._path, data, expected_signature, self._watch_root)
                return
            except OSError as error:
                last = error
                time.sleep(0.01)
        if temporary.exists():
            try:
                temporary.unlink()
            except OSError:
                pass
        raise last if last is not None else OSError('replace_bytes failed')

    def append_bytes(self, data: bytes) -> None:
        _contained_path(self._watch_root, self._path)
        self._path.parent.mkdir(parents=True, exist_ok=True)
        def write() -> None:
            with self._path.open('ab') as output:
                output.write(data)
        self._cache.append(self._path, data, self._watch_root, write)

    def move_to(self, destination: 'Storage_File') -> None:
        """Move this file to another adapter-owned location and invalidate both cache entries."""
        _contained_path(self._watch_root, self._path)
        _contained_path(destination._watch_root, destination._path)
        destination._path.parent.mkdir(parents=True, exist_ok=True)
        os.replace(self._path, destination._path)
        self._cache.invalidate(self._path)
        destination._cache.invalidate(destination._path)

    def delete(self) -> None:
        _contained_path(self._watch_root, self._path)
        if self._path.is_file():
            self._path.unlink()
        self._cache.invalidate(self._path)

    def summary(self) -> str:
        return 'A file on the host filesystem'

class Storage_Directory:

    def __init__(self, path: Path, cache: File_Content_Cache = file_content_cache, watch_root: Path | None = None) -> None:
        self._path = Path(path)
        self._cache = cache
        self._watch_root = Path(watch_root) if watch_root is not None else self._path

    def resource_key(self) -> str:
        return os.path.normcase(os.path.abspath(os.fspath(self._path)))

    def exists(self) -> bool:
        _contained_path(self._watch_root, self._path)
        return self._path.is_dir()

    def child_names(self) -> tuple[str, ...]:
        _contained_path(self._watch_root, self._path)
        try:
            return tuple(sorted(child.name for child in self._path.iterdir()))
        except FileNotFoundError:
            return ()

    def ensure(self) -> 'Storage_Directory':
        _contained_path(self._watch_root, self._path)
        self._path.mkdir(parents=True, exist_ok=True)
        return self

    def directory(self, name: str) -> 'Storage_Directory':
        candidate = _contained_path(self._watch_root, self._path / _host_segment(_child_name(name)))
        return Storage_Directory(candidate, self._cache, self._watch_root)

    def get_directory_by_path(self, uri_path: URI_Path) -> 'Storage_Directory':
        parts = _relative_path_parts(uri_path)
        candidate = _contained_path(self._path, self._path.joinpath(*(_host_segment(part) for part in parts)))
        return Storage_Directory(candidate, self._cache, self._watch_root)

    def create_unique_directory(self, prefix: str) -> 'Storage_Directory':
        name = _child_name(prefix)
        while True:
            candidate = self._path / f'{name}-{os.urandom(4).hex()}'
            _contained_path(self._watch_root, candidate)
            try:
                candidate.mkdir(parents=True)
            except FileExistsError:
                continue
            return Storage_Directory(candidate, self._cache, self._watch_root)

    def file(self, name: str) -> Storage_File:
        candidate = _contained_path(self._watch_root, self._path / _host_segment(_child_name(name)))
        return Storage_File(candidate, self._cache, self._watch_root)

    def get_file_by_path(self, uri_path: URI_Path) -> Storage_File:
        parts = _relative_path_parts(uri_path)
        candidate = _contained_path(self._path, self._path.joinpath(*(_host_segment(part) for part in parts)))
        return Storage_File(candidate, self._cache, self._watch_root)

    def iter_files(self) -> Iterator[tuple[URI_Path, Storage_File]]:
        root = self._path
        if not root.is_dir():
            return
        root_resolved = root.resolve(strict=False)
        for folder, folders, names in os.walk(root):
            current = Path(folder)
            folders[:] = [name for name in folders if not (current / name).is_symlink()]
            for name in names:
                path = Path(folder) / name
                try:
                    _contained_path(root_resolved, path)
                except ValueError:
                    continue
                relative = '/'.join(_uri_segment(part) for part in path.relative_to(root).parts)
                yield (URI_Path(relative), Storage_File(path, self._cache, self._watch_root))

    def summary(self) -> str:
        return 'A directory on the host filesystem'

def directory_at(path: Path | str) -> Storage_Directory:
    return Storage_Directory(Path(path))

class Storage_Lock:
    """An exclusive host lock exposed through the filesystem adapter boundary."""

    def __init__(self, path: Path, wait_at_most: float) -> None:
        self.path = Path(path)
        self.wait_at_most = max(0.0, float(wait_at_most))
        self._fd: int | None = None
        self._threads = threading.Lock()

    def __enter__(self) -> 'Storage_Lock':
        self._threads.acquire()
        try:
            self.path.parent.mkdir(parents=True, exist_ok=True)
            if self._fd is None:
                self._fd = os.open(str(self.path), os.O_RDWR | os.O_CREAT, 0o666)
            started = time.monotonic()
            while True:
                if os.name == 'nt':
                    import msvcrt
                    os.lseek(self._fd, 0, os.SEEK_SET)
                    try:
                        msvcrt.locking(self._fd, msvcrt.LK_NBLCK, 1)
                        return self
                    except OSError:
                        pass
                else:
                    import fcntl
                    try:
                        fcntl.flock(self._fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
                        return self
                    except OSError:
                        pass
                if time.monotonic() - started >= self.wait_at_most:
                    raise TimeoutError('a filesystem lock could not be taken')
                time.sleep(0.005)
        except BaseException:
            self._threads.release()
            raise

    def __exit__(self, *_: object) -> None:
        try:
            if self._fd is not None:
                if os.name == 'nt':
                    import msvcrt
                    os.lseek(self._fd, 0, os.SEEK_SET)
                    msvcrt.locking(self._fd, msvcrt.LK_UNLCK, 1)
                else:
                    import fcntl
                    fcntl.flock(self._fd, fcntl.LOCK_UN)
        finally:
            self._threads.release()

    def close(self) -> None:
        if self._fd is not None:
            try:
                os.close(self._fd)
            except OSError:
                pass
            self._fd = None
