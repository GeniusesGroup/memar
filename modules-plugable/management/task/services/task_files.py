#!/usr/bin/env python3
# For license and copyright information please see the LEGAL file in the code repository

from __future__ import annotations

# LEGACY ADAPTER — RETIRE AFTER MIGRATION: task.yaml remains live until Task graph
# migration and the owning domains' retirement checks have succeeded.  Its
# cleanup gate is widgets/migrate-relations/migrate-relations.md.
from importlib import import_module
import hashlib
from datetime import datetime, timezone
from pathlib import Path
from typing import Callable
from machine.console import fail
_m_errors = import_module('modules-plugable.management.task.errors.errors')
Task_Error_Changed = _m_errors.Task_Error_Changed
Task_Error_NotFound = _m_errors.Task_Error_NotFound
_tl = import_module('modules.management.timeline.services.timeline_files')
_header = import_module('modules.knowledge.text.services.header_text')
_m_fs_storage = import_module('bundles.memar_adaptor.fs.services.storage')
read_contents = _tl.read_contents
latest_content = _tl.latest_content
write_content = _tl.write_content
_m_plan_text = import_module('modules-plugable.knowledge.documentation.plan.services.plan_text')
_generation = import_module('modules-plugable.management.task.services.task_generation')
plan_skeleton = _m_plan_text.plan_skeleton
status_word = _m_plan_text.status_word
_m_record = import_module('modules-plugable.knowledge.documentation.documentation.primitive.record')
PLAN = _m_record.PLAN
REPORT = _m_record.REPORT
_m_plan_key = import_module('modules-plugable.knowledge.documentation.plan.primitive.plan_key')
PlanKey = _m_plan_key.PlanKey
_m_report_key = import_module('modules-plugable.knowledge.documentation.report.primitive.report_key')
ReportKey = _m_report_key.ReportKey
from modules.knowledge.label.primitive.label import Labels

TASK_FACTS_NAME = 'task.yaml'
AUTHOR = 'memar'
FACTS = ('title', 'depends_on', 'parent', 'conversation', 'project', 'participants', 'start_date', 'writer', 'converted_from')
LEGACY_FACTS = ('status', 'labels', 'priority_rank')
FRONT_KEY = {'title': PlanKey.TITLE, 'depends_on': PlanKey.DEPENDS_ON, 'parent': PlanKey.PARENT, 'conversation': PlanKey.CONVERSATION, 'project': PlanKey.PROJECT, 'start_date': PlanKey.START_DATE}
BLOCK_FACTS = ('participants',)
PLAIN_START = '"\'[]{}&*!|>%@`-?#,'


def _version(text: str) -> str:
    return hashlib.sha256(text.encode('utf-8')).hexdigest()[:16]


def line_end(line: str) -> str:
    return line[len(line.rstrip('\r\n')):] or '\n'


def _task_id(task) -> str:
    return task if isinstance(task, str) else Path(task).name


def has_task(folder, project: Path | None=None) -> bool:
    store = import_module('bundles.memar_adaptor.git.services.task_store')
    tid = _task_id(folder)
    if TASK_FACTS_NAME in (store.tree(tid, project) if project is not None else store.tree(tid)):
        return True
    if project is not None:
        return False
    if isinstance(folder, Path) and (folder / TASK_FACTS_NAME).is_file():
        return True
    if isinstance(folder, str):
        disk = import_module('bundles.memar.services.location.memar_location').task_dir(folder)
        return disk.is_dir() and (disk / TASK_FACTS_NAME).is_file()
    return False


def has_plan(folder, project: Path | None=None) -> bool:
    return has_task(folder, project)


def read_facts(folder, project: Path | None=None) -> dict | None:
    store = import_module('bundles.memar_adaptor.git.services.task_store')
    tid = _task_id(folder)
    data = (store.tree(tid, project) if project is not None else store.tree(tid)).get(TASK_FACTS_NAME)
    if data is not None:
        return _header.parse(data.decode('utf-8-sig').splitlines())
    if project is not None:
        return None
    disk = folder if isinstance(folder, Path) else import_module('bundles.memar.services.location.memar_location').task_dir(tid)
    try:
        data = _m_fs_storage.Storage_File(disk / TASK_FACTS_NAME, watch_root=disk).get_file_data()
    except OSError:
        return None
    return _header.parse(data.decode('utf-8-sig').splitlines())


def _front_of(facts: dict, task: str | None) -> tuple:
    front = {PlanKey.ID.key: task} if task else {}
    for key, value in facts.items():
        if key in FRONT_KEY:
            front[FRONT_KEY[key].key] = value
    return (front, status_word(facts.get('status', '')))


def plan_front(folder) -> tuple | None:
    facts = read_facts(folder)
    if facts is None:
        return None
    return _front_of(facts, _task_id(folder))


def _disk_folder(folder) -> Path:
    if isinstance(folder, Path) and folder.is_dir():
        return folder
    disk = import_module('bundles.memar.services.location.memar_location').task_dir(_task_id(folder))
    if disk.is_dir():
        return disk
    return Path(_task_id(folder))


def _latest_path(folder, kind: str) -> Path:
    content = latest_content(_disk_folder(folder), kind)
    name = _tl.content_name(content.number) if content else TASK_FACTS_NAME
    disk = _disk_folder(folder)
    if disk.is_dir():
        return disk / name
    return Path(_task_id(folder)) / name


def plan_path(folder: Path) -> Path:
    return _latest_path(folder, 'plan')


def report_path(folder: Path) -> Path:
    return _latest_path(folder, 'report')


def plan_text(folder: Path) -> str:
    return plan_body(folder) or ''


def report_text(folder: Path) -> str:
    content = latest_content(folder, 'report')
    return content.body if content else ''


def has_report(folder: Path) -> bool:
    return latest_content(folder, 'report') is not None


def record_names(names) -> list:
    if TASK_FACTS_NAME in names:
        return [TASK_FACTS_NAME, *sorted(name for name in names if _tl.CONTENT_PATTERN.match(name))]
    return []


def record_of(held: dict) -> tuple | None:
    if TASK_FACTS_NAME not in held:
        return None
    return _front_of(_header.parse(held[TASK_FACTS_NAME].decode('utf-8-sig').splitlines()), None)


def facts_named_project(data: bytes, name: str) -> bytes:
    lines = data.decode('utf-8-sig').splitlines(keepends=True)
    for index, line in enumerate(lines):
        if line.startswith('project:'):
            lines[index] = f'project: {_header.scalar(name)}{line_end(line)}'
            break
    return ''.join(lines).encode('utf-8')


def plan_body(folder: Path) -> str | None:
    if read_facts(folder) is None:
        return None
    content = latest_content(folder, 'plan')
    return content.body if content else ''


def report_lines(folder) -> list:
    content = latest_content(folder, 'report')
    if content is not None:
        front = ['---', f'{ReportKey.ID.written}: {_task_id(folder)}', '---']
        return [*front, *content.body.splitlines()]
    return []


def facts_bytes(facts: dict) -> bytes:
    return _header.render({key: facts[key] for key in FACTS if key in facts}, BLOCK_FACTS, BLOCK_FACTS).encode('utf-8')


def legacy_facts_bytes(facts: dict) -> bytes:
    """Serialize facts including legacy keys still read from old task.yaml on the records branch."""
    ordered = {key: facts[key] for key in (*FACTS, *LEGACY_FACTS) if key in facts}
    return _header.render(ordered, (*BLOCK_FACTS, 'labels'), (*BLOCK_FACTS, 'labels')).encode('utf-8')


def write_facts(folder, facts: dict) -> None:
    """Write facts onto the records branch for the task id (folder Path or id string)."""
    store = import_module('bundles.memar_adaptor.git.services.task_store')
    refused = import_module('bundles.memar_adaptor.git.services.branch').RecordRefused
    task = _task_id(folder)
    project = facts.get('project')
    try:
        store.put_files(task, {TASK_FACTS_NAME: facts_bytes(facts)}, Path(project) if project else None, message=f'Record task {task}\n')
    except refused as error:
        fail(f'task {task} could not be recorded on the records branch ({error})')


def create_task(folder, task: str, title: str, parent, conversation, project: Path, depends_on) -> None:
    opened = datetime.now(timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')
    write_facts(task, {'title': title, 'depends_on': depends_on, 'parent': parent, 'conversation': conversation, 'project': project, 'start_date': opened, 'writer': _generation.TASK_IDENTIFIER})


def _yaml_write(task_id: str, fact: str, value: str, expected: str, project=None) -> str:
    store = import_module('bundles.memar_adaptor.git.services.task_store')
    refused = import_module('bundles.memar_adaptor.git.services.branch').RecordRefused
    data = (store.tree(task_id, project) if project is not None else store.tree(task_id)).get(TASK_FACTS_NAME)
    if data is None:
        raise Task_Error_NotFound()
    pairs = _header.parse(data.decode('utf-8-sig').splitlines())
    if _version(pairs.get(fact, '')) != expected:
        raise Task_Error_Changed()
    pairs[fact] = value
    ordered = {key: pairs[key] for key in (*FACTS, *LEGACY_FACTS, *pairs) if key in pairs}
    rendered = _header.render(ordered, BLOCK_FACTS, BLOCK_FACTS).encode('utf-8')
    try:
        store.put_files(task_id, {TASK_FACTS_NAME: rendered}, Path(project) if project is not None else None, message=f'Record task {task_id}\n')
    except refused as error:
        fail(f'task {task_id} could not be recorded on the records branch ({error})')
    return _version(value)


class FileTaskStores:

    def __init__(self, resolve: Callable) -> None:
        self.resolve = resolve

    def _task(self, project, task) -> str | Path:
        resolved = self.resolve(project, task)
        if not has_task(resolved, project):
            raise Task_Error_NotFound()
        return resolved

    def _read(self, project, task, fact: str) -> tuple:
        text = (read_facts(self._task(project, task), project) or {}).get(fact, '')
        return (text, _version(text))

    def _replace(self, project, task, fact: str, value: str, expected: str) -> str:
        return _yaml_write(_task_id(self._task(project, task)), fact, value, expected, project)

    def read_status(self, project, task) -> tuple:
        return self._read(project, task, 'status')

    def read_labels(self, project, task) -> tuple:
        text, version = self._read(project, task, 'labels')
        return (Labels.read(text), version)

    def read_depends_on(self, project, task) -> tuple:
        dependency = import_module('modules-plugable.management.task.services.dependency')
        text, version = self._read(project, task, 'depends_on')
        return (dependency.DependsOn.of({PlanKey.DEPENDS_ON.key: text}), version)

    def replace_depends_on(self, project, task, cited, expected: str) -> str:
        return self._replace(project, task, 'depends_on', cited.text() if cited else '', expected)

    def read_priority_rank(self, project, task) -> tuple:
        return self._read(project, task, 'priority_rank')


def stores_at(folder) -> FileTaskStores:
    return FileTaskStores(lambda project, task: folder)


def stores() -> FileTaskStores:
    return FileTaskStores(lambda project, task: task)
