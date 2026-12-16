#!/usr/bin/env python3
# For license and copyright information please see the LEGAL file in the code repository
from __future__ import annotations

from modules.process.scheduler.primitive.invocation import service_invocation
from modules.process.scheduler.primitive.weight import Weight_Normal
from modules.identity.identifier.spelling import text
import argparse
from importlib import import_module
from typing import Callable
from machine.console import fail
from modules.knowledge.label.primitive.declared_label import DeclaredLabel
from modules.knowledge.label.primitive.label import Labels
_m_task_id = import_module('modules-plugable.management.task.services.task_identifier')
_m_rank = import_module('modules-plugable.identity.thing.priority.primitive.rank')
_m_priority = import_module('modules-plugable.identity.thing.priority.labels.Priority')
_m_errors = import_module('modules-plugable.management.task.widgets.migrate_status.errors.errors')
_m_find = import_module('modules.computer.software.services.project_find')
thing_id_of = _m_task_id.of_folder
Priority_Rank = _m_rank.Priority_Rank
Label_Priority = _m_priority.Label_Priority
MigrateStatus_Error_NoProject = _m_errors.MigrateStatus_Error_NoProject
MigrateStatus_Error_Differs = _m_errors.MigrateStatus_Error_Differs
from datetime import datetime, timezone
from modules.identity.identifier.adopt import service_id
SERVICE_IDENTIFIER = '20261122-T073054.435470068Z-911EFDA21B18B5E1'
SERVICE_SET_STATUS = '20261122-T062828.834637263Z-B24CCA907A12DA4B'
SERVICE_READ_STATUS = '20261122-T062828.782918123Z-980DE83B10EBACB7'
SERVICE_SET_PRIORITY = '20261112-T131513.069469882Z-814D92CA70B4D97E'
SERVICE_READ_PRIORITY = '20261112-T131513.892505842Z-8EC34CDE61E0A53B'
SERVICE_ATTACH_LABEL = '20261122-T062807.261274563Z-9A576BE190163752'
SERVICE_READ_LABELS = '20261122-T062807.897149376Z-B53DAE14C4E1117E'
READS = (SERVICE_READ_STATUS, SERVICE_READ_PRIORITY, SERVICE_READ_LABELS)
WRITES = (SERVICE_SET_STATUS, SERVICE_SET_PRIORITY, SERVICE_ATTACH_LABEL)
WORD_VERIFY = 'verify'
WORD_DRY_RUN = 'dry-run'
PAGE = 100
DEFAULT_NOTE = '(default lowest)'
NO_STATUS = '(none)'


class Migrate_Status_Difference:

    def __init__(self, line: str) -> None:
        self.text = line

    def line(self) -> str:
        return self.text

    def __str__(self) -> str:
        return self.text


class Migrate_Status_Plan:

    def __init__(self, planned: int, written: int, differences) -> None:
        self.planned = planned
        self.written = written
        self.differences = tuple(differences)


def _status_words() -> tuple[type, ...]:
    return import_module('modules-plugable.management.task.services.task_thing_services').status_words()


def _wanted(task: str, project, facts, pool: tuple[type, ...]) -> tuple:
    word, _ = facts.read_status(project, task)
    labels, _ = facts.read_labels(project, task)
    rank_text, _ = facts.read_priority_rank(project, task)
    member = DeclaredLabel.read_among(pool, str(word))
    pool_ids = {held.as_label.id for held in pool}
    others = tuple(label for label in labels if label.id not in pool_ids)
    rank = Priority_Rank.checked(rank_text) if str(rank_text).strip() else None
    return (member, others, rank)


def _held(task: str, services: dict, project) -> tuple:
    thing = text(thing_id_of(task))
    status_line = services[SERVICE_READ_STATUS].Invoke(thing=thing, project=project).splitlines()[0]
    status_key = status_line.split(' status ', 1)[1].split(',', 1)[0].strip()
    priority_line = services[SERVICE_READ_PRIORITY].Invoke(thing=thing, project=project)
    rank = None
    if DEFAULT_NOTE not in priority_line:
        rank = Priority_Rank(int(priority_line.split(' priority ', 1)[1].split()[0]))
    labels = Labels.read(services[SERVICE_READ_LABELS].Invoke(thing=thing, project=project))
    return (thing, status_key, rank, labels)


def _steps_and_differences(task: str, wanted: tuple, held: tuple, pool: tuple[type, ...]) -> tuple:
    member, others, rank = wanted
    _, status_key, current, labels = held
    own_ids = {each.as_label.id for each in pool}
    held_others = [label for label in labels if label.id not in own_ids]
    held_ids = {label.id for label in held_others}
    wanted_ids = {label.id for label in others}
    if rank is not None:
        wanted_ids.add(Label_Priority.as_label.id)
    steps = []
    differences = []
    if member is not None:
        if status_key != member.key:
            steps.append(('status', member))
            differences.append(f'{task} status {member.title} is not what the graph holds: {status_key}')
    elif status_key != NO_STATUS:
        differences.append(f'{task} status: the graph holds {status_key} and the facts name none')
    missing = [label for label in others if label.id not in held_ids]
    if missing:
        steps.append(('labels', tuple(missing)))
    for label in missing:
        differences.append(f'{task} label {label.title} is missing from the graph')
    for label in held_others:
        if label.id not in wanted_ids:
            differences.append(f'{task} label {label.title} is in the graph and not in the facts')
    if rank is not None and current != rank:
        steps.append(('rank', rank))
    lowest = Priority_Rank.of_absent()
    if (rank if rank is not None else lowest) != (current if current is not None else lowest):
        differences.append(f'{task} rank is {int(rank) if rank is not None else "absent"} in the facts and {int(current) if current is not None else "absent"} in the graph')
    return (steps, differences)


def _describe(step: tuple) -> str:
    kind, value = step
    if kind == 'status':
        return f'status {value.title}'
    if kind == 'labels':
        return 'labels ' + ', '.join(label.title for label in value)
    return f'rank {int(value)}'


def _apply(step: tuple, thing: str, services: dict, project) -> None:
    kind, value = step
    if kind == 'status':
        services[SERVICE_SET_STATUS].Invoke(thing=thing, word=value.title, project=project)
    elif kind == 'labels':
        for label in value:
            services[SERVICE_ATTACH_LABEL].Invoke(thing=thing, word=str(label), project=project)
    else:
        services[SERVICE_SET_PRIORITY].Invoke(thing=thing, word=str(int(value)), project=project)


def _called(registry, verify: bool, dry_run: bool) -> dict:
    needed = READS if verify or dry_run else READS + WRITES
    held = {service_id: registry.get_by_id(service_id) for service_id in needed}
    absent = [service_id for service_id, service in held.items() if service is None]
    if absent:
        fail(f'the migration calls services by their UUIDs and the registry lacks {", ".join(absent)}')
    return held


def migrate(project, ids: Callable, facts, registry, verify: bool, dry_run: bool, say: Callable[[str], None]) -> Migrate_Status_Plan:
    if project is None:
        raise MigrateStatus_Error_NoProject()
    services = _called(registry, verify, dry_run)
    pool = _status_words()
    read = [(task, _wanted(task, project, facts, pool)) for task in list(ids(project))]
    work = []
    differences = []
    for task, wanted in read:
        held = _held(task, services, project)
        steps, found = _steps_and_differences(task, wanted, held, pool)
        work.append((held[0], task, steps))
        differences.extend(found)
    if verify:
        for line in differences:
            say(line)
        if differences:
            raise MigrateStatus_Error_Differs([Migrate_Status_Difference(line) for line in differences])
        return Migrate_Status_Plan(0, 0, ())
    planned = sum(len(steps) for _, _, steps in work)
    written = 0
    for thing, task, steps in work:
        for step in steps:
            if dry_run:
                say(f'{task} would set {_describe(step)}')
                continue
            _apply(step, thing, services, project)
            written += 1
            say(f'{task} set {_describe(step)}')
    return Migrate_Status_Plan(planned, written, ())


def _task_ids(project) -> list[str]:
    find_tasks = import_module('modules-plugable.management.task.services.list').find_tasks
    return [task.id for task in find_tasks(project=project)]


def run_migration(project, verify: bool, dry_run: bool, registry=None) -> str:
    if project is None:
        fail(str(MigrateStatus_Error_NoProject()))
    if registry is None:
        registry = import_module('modules.process.service.services.register-service.composition').process_services()
    facts = import_module('modules-plugable.management.task.services.task_files').stores()
    listed = _task_ids(project)
    try:
        plan = migrate(project, lambda _: listed, facts, registry, verify, dry_run, print)
    except MigrateStatus_Error_Differs as error:
        fail(str(error))
    if verify:
        return 'the graph agrees with the task facts'
    return f'planned {plan.planned}, written {plan.written}'


class Migrate_Status:

    def __init__(self, registry=None) -> None:
        self.registry = registry

    def GetServiceIdentifier(self):
        return SERVICE_IDENTIFIER

    def GetTypeIdentifier(self):
        return self.GetServiceIdentifier()

    def summary(self) -> str:
        return 'Migrate Status'

    def GetWeight(self):
        return Weight_Normal

    @service_invocation
    def Invoke(self, *, thing=None, word=None, project=None, only_from=None):
        if word not in (None, WORD_VERIFY, WORD_DRY_RUN):
            fail(f'service {SERVICE_IDENTIFIER} takes the word {WORD_VERIFY} or {WORD_DRY_RUN}, or none; {word!r} is neither')
        return run_migration(project, word == WORD_VERIFY, word == WORD_DRY_RUN, self.registry)


def describe_arguments(parser: argparse.ArgumentParser) -> None:
    _m_find.add_project_flags(parser, 'the project whose tasks are migrated', required=True)
    parser.add_argument('--verify', action='store_true', help='write nothing, say every difference between the graph and the task facts, and exit non-zero when there is one')
    parser.add_argument('--dry-run', action='store_true', help='write nothing and say what a run would write')


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description='Copy the status, labels and priority rank of every task of a project from task.yaml into the project graph.')
    describe_arguments(parser)
    args = parser.parse_args(argv)
    print(run_migration(_m_find.project_from_args(args), args.verify, args.dry_run))


def register_services(services) -> None:
    services.register(Migrate_Status(services))


if __name__ == '__main__':
    main()
