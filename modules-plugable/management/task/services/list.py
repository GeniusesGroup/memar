#!/usr/bin/env python3
# For license and copyright information please see the LEGAL file in the code repository

"""modules-plugable/management/task/services/list.py — the task folders a caller asks for, listed.

A folder is found again by what its plan says — the id, the title, the project,
the status — because an id says only when a task opened, not what it is
about; `list` reads every plan to answer, and that is cheap next to a task
that starts over because it could not find the one it continues.

The tasks of one conversation are listed together. One task is one task,
so a conversation is several tasks, and a person going back to it asks for
all of them: the conversation's tasks sit next to each other, the group
placed where its newest task falls, newest first inside it. A conversation
is named by any task in it — the first one's id is what the others record,
and a task asked for by its own id is read for the conversation it records;
a first task that has been swept is still the name its conversation goes by.

What is listed by default is Memar's own tasks alone. A project that keeps
its tasks in its own location keeps them for itself, and a list of every
project's tasks mixed into Memar's answers no question one task asks.
`--project` asks for one project's tasks wherever they lie: every task
folder in its own locations (`task_location.locations_of`), and every
other one whose plan names that project, from whatever folder `list` is run
in. The project is always named, a folder or a name the registry resolves
(`memar software find`); the folder `list` is run in is never read. A conversation crosses projects, since a delegated task may be another
project's, so `--conversation` looks in every location Memar has recorded.

A task whose plan and report disagree is marked where its status is shown,
because the two are written by one agent at two moments, and the list is where
the next one looks: a report whose Status is blocked under a plan still marked
active, or a status the plan's vocabulary does not have, is a task that will
be misread — kept forever, or picked up as finished. What disagrees is
`task_report`'s answer.
"""
from __future__ import annotations
from importlib import import_module
Label_Status = import_module('modules-plugable.knowledge.label.status.labels.Status').Label_Status
import argparse
from pathlib import Path
from typing import Callable
from machine.console import fail, note
_m_dependency = import_module('modules-plugable.management.task.services.dependency')
DEPENDS_FOR = _m_dependency.DEPENDS_FOR
Reader = _m_dependency.Reader
_m_concerns = import_module('modules-plugable.management.task.services.concerns')
concerns = _m_concerns.concerns
_m_depends = import_module('modules-plugable.management.task.services.depends')
DEPENDS_COMMAND = _m_depends.DEPENDS_COMMAND
concerns_for = _m_depends.concerns_for
notes_for = _m_depends.notes_for
reconcile_all = _m_depends.reconcile_all
_m_folder = import_module('modules-plugable.management.task.services.folder')
Task = _m_folder.Task
folder_of = _m_folder.folder_of
measured_idle = _m_folder.measured_idle
read_task = _m_folder.read_task
task_folders = _m_folder.task_folders
from modules.computer.software.services.project_find import add_project_flags, project_by_path, project_from_args
_m_task_location = import_module('modules-plugable.management.task.services.task_location')
locations_of = _m_task_location.locations_of
project_root = _m_task_location.project_root
same_path = _m_task_location.same_path
_m_plan_text = import_module('modules-plugable.knowledge.documentation.plan.services.plan_text')
status_word = _m_plan_text.status_word
rank_of = import_module('modules-plugable.management.task.services.task_thing_services').read_priority_rank
_m_things = import_module('modules-plugable.management.task.services.task_thing_services')
read_status_key = _m_things.read_status_key
project_for = _m_things.project_for
read_labels = import_module('modules-plugable.management.task.services.task_thing_services').read_labels
_m_record = import_module('modules-plugable.knowledge.documentation.documentation.primitive.record')
PLAN = _m_record.PLAN
_m_report_text = import_module('modules-plugable.knowledge.documentation.report.services.report_text')
disagreement = _m_report_text.disagreement
read_report_status = _m_report_text.read_report_status
from modules.computer.software.primitive.project_name import ProjectName
_m_plan_key = import_module('modules-plugable.knowledge.documentation.plan.primitive.plan_key')
PlanKey = _m_plan_key.PlanKey
LIST_COMMAND = 'list'
NO_PLAN = '(no plan)'
NO_FRONT_MATTER = '(plan has no front matter)'
UNREADABLE_PLAN = '(plan cannot be read)'
DISAGREES = 'disagrees:'
CONCERNS = 'concerns:'

def matches(task: Task, text: str) -> bool:
    """Whether TEXT is in the task's id, title, or project, in any case.

    The id counts because it is how a task is named when one is continued:
    a caller holding `20261009T` asks for the tasks it prefixes, not for a
    title it never saw.
    """
    front = task.front or {}
    fields = (task.id, front.get(PlanKey.TITLE.key, ''), front.get(PlanKey.PROJECT.key, ''))
    needle = text.casefold()
    return any((needle in field.casefold() for field in fields))

def has_status(task: Task, status: str, project: Path | None=None) -> bool:
    """Whether TASK's plan is in STATUS, named in any case."""
    if not (task.has_plan and task.readable):
        return False
    return read_status_key(task.id, project if project is not None else project_for(task)) == status_word(status)

def conversation_named_by(task_id: str) -> str:
    """The conversation TASK_ID belongs to: the one its plan records, else its own id."""
    folder = folder_of(task_id)
    if folder.is_dir():
        return read_task(folder).conversation
    return task_id

def grouped(tasks: list[Task]) -> list[Task]:
    """TASKS, newest first, with each conversation's tasks next to each other."""
    groups: dict[str, list[Task]] = {}
    for task in tasks:
        groups.setdefault(task.conversation, []).append(task)
    return [task for group in groups.values() for task in group]

def project_of(project: str | None) -> Path | None:
    """The project the folder PROJECT is, its git top-level, None when none was asked.

    The flags (`add_project_flags`) have already turned a name into a folder;
    what arrives here is a folder, and `project_by_path` refuses an empty value
    or one that is not a folder. The folder the process runs in is never read.
    """
    if project is None:
        return None
    return project_root(project_by_path(project))

def of_project(task: Task, project: Path, own: list[Path]) -> bool:
    """Whether TASK is PROJECT's: it lies in one of OWN, its locations, or its plan names PROJECT."""
    if any((same_path(task.path.parent, location) for location in own)):
        return True
    named = (task.front or {}).get(PlanKey.PROJECT.key, '').strip()
    return bool(named) and same_path(named, project)

def find_tasks(text: str | None=None, status: str | None=None, conversation: str | None=None, project: Path | None=None) -> list[Task]:
    """The tasks in scope, newest first and grouped by conversation, filtered by TEXT, STATUS, CONVERSATION, and PROJECT.

    The scope is Memar's own tasks, or every recorded location's too when a
    CONVERSATION or a PROJECT is asked for.
    """
    own = locations_of(project) if project is not None else []
    everywhere = conversation is not None or project is not None
    store = import_module('bundles.memar_adaptor.git.services.task_store')
    store.scan((_m_folder.TASK_FACTS_NAME,))
    try:
        tasks = [read_task(folder) for folder in task_folders(projects=everywhere, locations=own)]
    finally:
        store.forget_scan()
    if project is not None:
        # LEGACY MIGRATION: include the named records store directly; older
        # locations are still searched until their records have been migrated.
        # The store's project context, not a task.yaml field, scopes these IDs.
        records = store.task_branch.read_named_of_all(project, (_m_folder.TASK_FACTS_NAME,))
        in_project = [_m_folder.task_from_facts_bytes(task_id, files[_m_folder.TASK_FACTS_NAME])
                      for task_id, files in records.items() if _m_folder.TASK_FACTS_NAME in files]
        project_ids = {task.id for task in in_project}
        # Many recorded tasks have the same project and the same virtual
        # scratch parent. Resolve each distinct pair once, not once per task.
        matches_project = {}
        kept = []
        for task in tasks:
            named = (task.front or {}).get(PlanKey.PROJECT.key, '').strip()
            key = (task.disk.parent if task.disk is not None else None, named)
            if key not in matches_project:
                matches_project[key] = of_project(task, project, own)
            if matches_project[key]:
                kept.append(task)
        tasks = in_project + [task for task in kept if task.id not in project_ids]
        task_id_type = import_module('modules-plugable.management.task.primitive.task_id').TaskId
        tasks.sort(key=lambda task: task_id_type.order_key(task.id), reverse=True)
    if text:
        tasks = [task for task in tasks if matches(task, text)]
    if status is not None:
        tasks = [task for task in tasks if has_status(task, status, project)]
    if conversation is not None:
        wanted = conversation_named_by(conversation)
        tasks = [task for task in tasks if task.conversation == wanted]
    return grouped(tasks)

def print_task(task: Task, *, idle: float | None=None, reader: Reader | None=None, everyone: list[Task] | None=None,
               stdout=None, stderr=None) -> None:
    """One list line and its notes; IDLE when measured; with READER, the task's dependencies and who depends on it, among EVERYONE."""
    import sys
    stdout = sys.stdout if stdout is None else stdout
    stderr = sys.stderr if stderr is None else stderr
    def say(message: str) -> None:
        print(f'    {message}', file=stderr)
    if not task.has_plan:
        print(f'{task.id}  {NO_PLAN}', file=stdout)
    elif not task.readable:
        print(f'{task.id}  {UNREADABLE_PLAN}', file=stdout)
    elif task.front is None:
        print(f'{task.id}  {NO_FRONT_MATTER}', file=stdout)
    else:
        print(f"{task.id}  {task.front.get('title', '')}", file=stdout)
        say(f"project: {task.front.get('project', '')}")
    if task.has_plan and task.readable:
        held_status = read_status_key(task.id, project_for(task))
        say(f"status: {held_status or 'none'}")
        say(f'priority: {rank_of(task.id, project_for(task))}')
        status_ids = {member.id for member in Label_Status.members()}
        labels = tuple(label for label in read_labels(task.id, project_for(task)) if label.id not in status_ids)
        if labels:
            say(f"labels: {', '.join((label.title for label in labels))}")
        why = disagreement(held_status, read_report_status(task.path))
        if why:
            say(f'{DISAGREES} {why}')
        for concern in concerns(task):
            say(f'{CONCERNS} {concern}')
        if reader is not None:
            for line in notes_for(task, reader, everyone or []):
                say(line)
            for concern in concerns_for(task, reader):
                say(f'{CONCERNS} {concern}')
    if task.parent:
        say(f'parent: {task.parent}')
    if task.conversation != task.id:
        say(f'conversation: {task.conversation}')
    if idle is not None:
        say(f'idle: {idle:.1f} days')
    say(f'path: {task.path}')

def list_tasks(text: str | None=None, status: str | None=None, idle_days: float | None=None, conversation: str | None=None, project: str | None=None,
               *, stdout=None, stderr=None) -> None:
    """`list`: print the tasks asked for, or say that none matches; PROJECT empty is the current one."""
    import sys
    stdout = sys.stdout if stdout is None else stdout
    stderr = sys.stderr if stderr is None else stderr
    if idle_days is not None and idle_days < 0:
        fail('--idle-days counts days waited; it cannot be negative')
    shown = 0
    # TODO(memory-port): this reads every task's plan twice (two calls of find_tasks); with the memory port (task 20261023-T074643Z-5420) read each record once per command, in one batch.
    everyone = find_tasks(None, None, conversation, project_of(project))
    reader = Reader(None)
    reconcile_all(everyone, reader)
    everyone = find_tasks(None, None, conversation, project_of(project))
    chosen = grouped([task for task in everyone if (not text or matches(task, text)) and (status is None or has_status(task, status))])
    for task in chosen:
        idle = measured_idle(task.path) if idle_days is not None else None
        if idle_days is not None and (idle is None or idle < idle_days):
            continue
        print_task(task, idle=idle, reader=reader, everyone=everyone, stdout=stdout, stderr=stderr)
        shown += 1
    if not shown:
        asked = text or status is not None or idle_days is not None or (conversation is not None) or (project is not None)
        print('    no task folder matches' if asked else '    no task folder', file=stderr)

def describe(verbs) -> Callable[[argparse.Namespace], None]:
    """`memar task_list`."""
    lister = verbs.add_parser(LIST_COMMAND, help='refuse unbounded task listing; use task_ids, text_find, or task_claims to find a task', description='Unbounded task listing is refused because an agent cannot hold every task. Find tasks with a narrowing query: `memar task_ids --words W` (or --label, --parent, --conversation), `memar text_find --from tasks`, or `memar task_claims N`. Read one task with `memar git_show_task_records`.')
    lister.add_argument('text', nargs='?', metavar='TEXT', help='show only tasks whose id, title, or project holds TEXT, in any case; one word or a short phrase, not a question to answer')
    lister.add_argument('--status', type=status_word, choices=Label_Status.keys(PLAN.kind), default=None, help='show only tasks whose task has this status')
    lister.add_argument('--idle-days', type=float, default=None, metavar='DAYS', help='show only tasks in which nothing has changed for at least DAYS days, and say how long')
    lister.add_argument('--conversation', default=None, metavar='ID', help='show only the tasks of the conversation the task ID belongs to, wherever they lie')
    add_project_flags(lister, "show every task of the project: those in its own task location and those in Memar's whose plan names it; the calling folder is never read and one of the two is required to ask for a project")
    return run

def run(args: argparse.Namespace) -> None:
    fail(str(import_module('modules-plugable.management.task.services.ids').ListRefused()))
