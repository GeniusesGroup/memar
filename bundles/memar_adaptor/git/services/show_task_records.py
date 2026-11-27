#!/usr/bin/env python3
# For license and copyright information please see the LEGAL file in the code repository
from __future__ import annotations
from importlib import import_module
_m_memar_location = import_module('bundles.memar.services.location.memar_location')
RECORDS_BRANCH = _m_memar_location.RECORDS_BRANCH
_m_fs_storage = import_module('bundles.memar_adaptor.fs.services.storage')
import sys
from pathlib import Path, PurePosixPath
from machine.console import fail
from . import branch as task_branch
from .branch import folder_on_branch, reference
_m_dependency = import_module('modules-plugable.management.task.services.dependency')
Reader = _m_dependency.Reader
_m_depends = import_module('modules-plugable.management.task.services.depends')
concerns_for = _m_depends.concerns_for
home_of = _m_depends.home_of
notes_for = _m_depends.notes_for
_m_list = import_module('modules-plugable.management.task.services.list')
find_tasks = _m_list.find_tasks
_m_folder = import_module('modules-plugable.management.task.services.folder')
folder_of = _m_folder.folder_of
read_task = _m_folder.read_task
_m_task_files = import_module('modules-plugable.management.task.services.task_memory')
has_task = _m_task_files.has_task
_m_tl = import_module('modules.management.timeline.services.timeline_files')
_m_report_text = import_module('modules-plugable.knowledge.documentation.report.services.report_text')
decisions_needed = _m_report_text.decisions_needed
handback_problem = _m_report_text.handback_problem
from modules.computer.software.primitive.project_name import ProjectName
SHOW_COMMAND = 'show-task-records'
PROJECT_REQUIRED = f"name the project the task belongs to with {ProjectName.either_words()}: the branch is the project's"

def _relative(path: str) -> str:
    posix = path.replace('\\', '/')
    parts = PurePosixPath(posix).parts
    if not path or posix.startswith('/') or ':' in posix or any((part in ('..', '.') for part in parts)):
        fail(f"{path!r} is not a path inside the task's folder; name it from the folder, like docs/note.md")
    return PurePosixPath(posix).as_posix()

def listing(task_id: str, project_path: Path) -> list[str]:
    folder = folder_of(task_id)
    if folder.is_dir():
        found = sorted((path.relative_to(folder).as_posix() for path in folder.rglob('*') if path.is_file()))
        if found:
            return found
    found = sorted(task_branch.held(project_path, task_id))
    if found:
        return found
    fail(f'no task {task_id}: {RECORDS_BRANCH} of {project_path} holds nothing for it')
    return []

def _kind_label(name: str) -> str | None:
    lower = name.strip().lower()
    if lower == 'plan':
        return 'plan'
    if lower == 'report':
        return 'report'
    return None

def _content_number(name: str) -> str | None:
    stem = Path(name).stem
    if stem.startswith('content.'):
        digits = stem[len('content.'):]
        if digits.isdigit():
            return str(int(digits))
    return None

def _names(folder: Path, task_id: str, project_path: Path) -> list[str]:
    names = set(task_branch.held(project_path, task_id))
    if folder.is_dir():
        names.update((entry.name for entry in folder.iterdir() if entry.is_file()))
    return sorted(names)

def _read_kinds(folder: Path, task_id: str, project_path: Path) -> dict[str, tuple[str, bytes]]:
    best: dict[str, tuple[int, str, bytes]] = {}
    branch_files = task_branch.held(project_path, task_id)
    names = set(branch_files)
    if folder.is_dir():
        names.update(entry.name for entry in folder.iterdir() if entry.is_file())
    candidates = [(int(number), name) for name in names if (number := _content_number(name)) is not None]
    local = {name: _m_fs_storage.Storage_File(folder / name, watch_root=folder).get_file_data() for _, name in candidates
             if folder.is_dir() and (folder / name).is_file()}
    branch_names = [name for _, name in candidates if name not in local]
    branch_data = task_branch.read_blobs(project_path, {name: branch_files[name] for name in branch_names if name in branch_files})
    for rank, name in candidates:
        data = local.get(name, branch_data.get(name))
        if data is None:
            continue
        content = _m_tl.content_of(rank, data)
        kind = content.header.get('kind')
        if kind not in ('plan', 'report'):
            continue
        if kind not in best or rank > best[kind][0]:
            best[kind] = (rank, name, data)
    return {kind: (f'{kind} (content {rank})', data) for kind, (rank, _name, data) in best.items()}

def _read_kind(folder: Path, task_id: str, project_path: Path, kind: str) -> tuple[str, bytes] | None:
    return _read_kinds(folder, task_id, project_path).get(kind)

def _read_blob(folder: Path, task_id: str, project_path: Path, name: str) -> tuple[str, bytes] | None:
    local = folder / name
    if folder.is_dir() and local.is_file():
        return (str(local), _m_fs_storage.Storage_File(local, watch_root=folder).get_file_data())
    data = task_branch.read(project_path, task_id, name)
    if data is not None:
        return (f'{reference(task_id)}{name}', data)
    return None

def show(task_id: str, project_path: Path, files: list[str], *, stdout=None) -> None:
    stdout = sys.stdout if stdout is None else stdout
    folder = folder_of(task_id)
    if not files:
        printed = 0
        kinds = _read_kinds(folder, task_id, project_path)
        for kind in ('plan', 'report'):
            held = kinds.get(kind)
            if held is None:
                continue
            label, data = held
            try:
                text = data.decode('utf-8-sig')
            except UnicodeDecodeError:
                fail(f'{label} of task {task_id} is not text, so it is not printed')
            stdout.write(f'=== {label} ===\n{text}')
            if not text.endswith('\n'):
                stdout.write('\n')
            stdout.write('\n')
            printed += 1
        if printed == 0:
            fail(f'no plan or report content for task {task_id} on {RECORDS_BRANCH} of {project_path}; `show --list` names what it has')
        if has_task(folder) or has_task(task_id):
            dependency_lines(read_task(task_id), project_path, stdout=stdout)
        return
    for raw in files:
        kind = _kind_label(raw)
        if kind is not None:
            held = _read_kind(folder, task_id, project_path, kind)
            if held is None:
                fail(f'no {kind} content for task {task_id} on {RECORDS_BRANCH} of {project_path}; `show --list` names what it has')
            label, data = held
            header = f'=== {label} ==='
        else:
            name = _relative(raw)
            blob = _read_blob(folder, task_id, project_path, name)
            if blob is None:
                where = f'in {folder}, and ' if folder.is_dir() else ''
                fail(f'{name} of task {task_id} is not {where}on the branch {RECORDS_BRANCH} of {project_path} ({folder_on_branch(task_id)}/{name}); `show --list` names the files it has')
            source, data = blob
            header = f'=== {name} ({source})'
        try:
            text = data.decode('utf-8-sig')
        except UnicodeDecodeError:
            fail(f'{raw} of task {task_id} is not text, so it is not printed')
        stdout.write(f'{header}\n{text}')
        if not text.endswith('\n'):
            stdout.write('\n')
        stdout.write('\n')

def dependency_lines(task, project_path: Path, *, stdout=None) -> None:
    stdout = sys.stdout if stdout is None else stdout
    reader = Reader(home_of(task) or project_path)
    everyone = {each.id: each for each in [*find_tasks(), *find_tasks(project=project_path)]}
    lines = [*notes_for(task, reader, everyone.values()), *(f'concerns: {each}' for each in concerns_for(task, reader))]
    if lines:
        stdout.write('=== dependencies\n' + '\n'.join(lines) + '\n\n')

def hand_back(task_id: str, *, stdout=None) -> None:
    stdout = sys.stdout if stdout is None else stdout
    folder = folder_of(task_id)
    task = read_task(folder) if folder.is_dir() else read_task(task_id)
    if not task.has_plan:
        fail(f'no task {task_id} on {RECORDS_BRANCH}')
    _m_things = import_module('modules-plugable.management.task.services.task_thing_services')
    held_status = _m_things.read_status_key(task.id, _m_things.project_for(task))
    lines = [f"Status: {held_status or '(none)'}", f'Report: {RECORDS_BRANCH}:{folder_on_branch(task_id)}/ (timeline)']
    problem = handback_problem(folder, held_status)
    if problem:
        lines.append(f'Not a hand-back: {problem}')
    else:
        lines.extend(decisions_needed(folder))
    stdout.write('\n'.join(lines) + '\n')

report_hand_back = hand_back

def show_records(*, task_id: str, project: Path, file: tuple[Path, ...] | None = None,
                 list: bool = False, hand_back: bool = False, context=None) -> None:
    stdout = sys.stdout if context is None else context.stdout
    if project is None:
        fail(PROJECT_REQUIRED)
    if hand_back:
        report_hand_back(task_id, stdout=stdout)
        return
    if list:
        for name in listing(task_id, project):
            stdout.write(f'{name}\n')
        return
    show(task_id, project, tuple(str(path) for path in (file or ())), stdout=stdout)

declare = import_module('modules.process.service.primitive.declaration').declare
DECLARATIONS = (
    declare(show_records, name=SHOW_COMMAND, summary="print a task's latest plan and report by kind, or named files, from the records branch",
            takes=('task_id', 'project', 'file', 'list', 'hand_back'),
            description=f"Print the latest **plan** and **report** contents of TASK_ID (found by kind on its\ntimeline, not by a filename), or the files named with --file, each under a line\nsaying where it came from. Prefer no --file: agents read plan and report as kinds.\n`--file plan` or `--file report` select by kind; a rare blob may still be named as a\npath under the task's tree. Material is read from the branch {RECORDS_BRANCH} of the\nproject (required). --list prints the raw tree names for debugging, not for ordinary\nagent work.\n\nA task that waits on another resumes when the owner says a task it waits for is done, or when\nevery task its Depends_on cites is Complete. It reads the hand-back alone (--hand-back),\nand no more of the report unless a step names a part; a task not Complete, or one holding\ndecisions, has its decisions answered as `memar agency_get_task_questions_answer_brief` says, and what that leaves goes to the owner, before the plan goes on. The decisions made are consumed, not\nargued again, unless the chat's own work meets a problem with one. A report is a claim: read the passages it cites, at the cited lines, before\nbuilding on it.",
            help={'task_id': 'the task whose records to print', 'file': 'optional: `plan` or `report` (by kind), or a rare path under the task tree; without it, latest plan and report', 'list': 'print the names of the files the task has, one a line, instead of their text', 'hand_back': "print only the task's hand-back: Status, timeline place, and Decisions needed lines — never a content filename"}),
)
