#!/usr/bin/env python3
# For license and copyright information please see the LEGAL file in the code repository

from __future__ import annotations
from modules.identity.identifier.spelling import fresh, text
from importlib import import_module
import os
import re
import stat
from datetime import datetime, timezone
from pathlib import Path
from typing import Callable, NamedTuple
_m_errors = import_module('modules.management.timeline.errors.placement')
Timeline_Error_Changed = _m_errors.Timeline_Error_Changed
Timeline_Error_NotFound = _m_errors.Timeline_Error_NotFound
_m_header = import_module('modules.knowledge.text.services.header_text')
_m_fs_storage = import_module('bundles.memar_adaptor.fs.services.storage')

CONTENT_WIDTH = 5
CONTENT_EXTENSION = '.md'
CONTENT_PATTERN = re.compile(rf'^content\.(\d{{{CONTENT_WIDTH}}}){re.escape(CONTENT_EXTENSION)}$')
INSTANT_FORMAT = '%Y-%m-%dT%H:%M:%SZ'


class Content(NamedTuple):
    number: int
    header: dict
    body: str


def is_content_file(path: Path) -> bool:
    return CONTENT_PATTERN.match(path.name) is not None


def content_name(number: int) -> str:
    return f'content.{number:0{CONTENT_WIDTH}d}{CONTENT_EXTENSION}'


def _task_id(folder) -> str:
    return folder if isinstance(folder, str) else Path(folder).name


def _tree(folder: Path) -> dict[str, bytes] | None:
    """Records-branch bytes for the task id, or None to read a real disk directory.

    The store wins when the id is on the branch, even if a scratch Path for the
    same id exists — so a test mkdir under tasks_root cannot hide branch state.
    """
    store = import_module('bundles.memar_adaptor.git.services.task_store')
    tid = _task_id(folder)
    if store.on_branch(tid):
        return store.tree(tid)
    if isinstance(folder, Path) and folder.is_dir():
        return None
    return {}


def numbers(folder: Path) -> list:
    held = _tree(folder)
    if held is None:
        try:
            names = [entry.name for entry in folder.iterdir()]
        except OSError:
            return []
    else:
        names = list(held)
    return sorted(int(match.group(1)) for match in map(CONTENT_PATTERN.match, names) if match)


def content_of(number: int, data: bytes) -> Content:
    text = data.decode('utf-8-sig')
    lines = text.splitlines(keepends=True)
    if lines and lines[0].strip() == '---':
        for end in range(1, len(lines)):
            if lines[end].strip() == '---':
                return Content(number, _m_header.parse([line.rstrip('\r\n') for line in lines[1:end]]), ''.join(lines[end + 1:]))
    return Content(number, {}, text)


def read_content_file(folder: Path, number: int) -> Content:
    name = content_name(number)
    held = _tree(folder)
    if held is None:
        return content_of(number, _m_fs_storage.Storage_File(folder / name, watch_root=folder).get_file_data())
    data = held.get(name)
    if data is None:
        raise FileNotFoundError(name)
    return content_of(number, data)


def read_contents(folder: Path) -> list:
    return [read_content_file(folder, number) for number in numbers(folder)]


def latest_content(folder: Path, kind: str) -> Content | None:
    found = [content for content in read_contents(folder) if content.header.get('kind') == kind]
    return found[-1] if found else None


def _newer_than(folder: Path, kind: str, follows: int, below: int | None = None) -> bool:
    return any(content.header.get('kind') == kind and content.number > follows and (below is None or content.number < below) for content in read_contents(folder))


def write_content(folder: Path, kind: str, text: str, author: str, follows: int | None = None, refs=(), fields: dict | None = None, placed_at: str | None = None) -> int:
    header = {'kind': kind, 'author': author, 'placed_at': placed_at or datetime.now(timezone.utc).strftime(INSTANT_FORMAT)}
    if follows:
        header['follows'] = str(follows)
    if refs:
        header['refs'] = '\n'.join(refs)
    header.update({key: str(value) for key, value in (fields or {}).items()})
    rendered = f'---\n{_m_header.render(header, ("refs",))}---\n{text}'
    data = rendered.encode('utf-8')
    while True:
        if follows is not None and _newer_than(folder, kind, follows):
            raise Timeline_Error_Changed()
        held = numbers(folder)
        number = (held[-1] if held else 0) + 1
        name = content_name(number)
        tree = _tree(folder)
        if tree is not None:
            store = import_module('bundles.memar_adaptor.git.services.task_store')
            tid = _task_id(folder)
            if name in tree:
                continue
            store.put_files(tid, {name: data}, message=f'Record {name} for task {tid}\n')
            if follows is not None and _newer_than(folder, kind, follows, below=number):
                raise Timeline_Error_Changed()
            return number
        path = folder / name
        try:
            handle = path.open('x', encoding='utf-8', newline='\n')
        except FileExistsError:
            continue
        with handle:
            handle.write(rendered)
        os.chmod(path, stat.S_IREAD)
        if follows is not None and _newer_than(folder, kind, follows, below=number):
            os.chmod(path, stat.S_IREAD | stat.S_IWRITE)
            path.unlink()
            raise Timeline_Error_Changed()
        return number


def add_text(folder: Path, kind: str, text: str, author: str, refs=(), fields: dict | None = None) -> int:
    latest = latest_content(folder, kind)
    return write_content(folder, kind, text, author, follows=latest.number if latest else None, refs=refs, fields=fields)


class FileTimeline:

    def __init__(self, resolve: Callable, exists: Callable, home: Path | None = None, refs=()) -> None:
        self.refs = tuple(refs)
        self.resolve = resolve
        self.exists = exists
        self.home = home
        self.pending: dict = {}

    def _folder(self, timeline) -> Path:
        folder = self.resolve(timeline)
        if not self.exists(folder):
            raise Timeline_Error_NotFound()
        return folder

    def add_content(self, kind: str, text: str) -> str:
        content = text(fresh())
        self.pending[content] = (kind, text)
        return content

    def read_content(self, content: str) -> tuple:
        if content in self.pending:
            kind, text = self.pending[content]
            return (kind, text, True)
        if self.home is not None:
            for held in reversed(read_contents(self.home)):
                if held.header.get('content') == content:
                    return (held.header.get('kind', ''), held.body, True)
        return ('', '', False)

    def read_latest_placement(self, timeline, kind: str) -> tuple:
        held = latest_content(self._folder(timeline), kind)
        return (held.number, held.header.get('content', ''), True) if held else (0, '', False)

    def add_placement(self, timeline, content: str, kind: str, placer: str, placed_at: int, after: int) -> int:
        folder = self._folder(timeline)
        _, text, found = self.read_content(content)
        if not found:
            raise Timeline_Error_NotFound()
        instant = datetime.fromtimestamp(placed_at, timezone.utc).strftime(INSTANT_FORMAT)
        number = write_content(folder, kind, text, placer, follows=after, refs=self.refs, fields={'content': content}, placed_at=instant)
        self.pending.pop(content, None)
        return number
