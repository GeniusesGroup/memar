#!/usr/bin/env python3
# For license and copyright information please see the LEGAL file in the code repository
from __future__ import annotations
from modules.identity.identifier.errors.invalid_value import Identifier_Error_InvalidValue
from modules.identity.identifier.spelling import text
from importlib import import_module
from pathlib import Path
from typing import Any
import sys
from modules.knowledge.label.primitive.label import Label, Labels
_m_record = import_module('modules-plugable.knowledge.documentation.documentation.primitive.record')
PLAN = _m_record.PLAN
Label_Status = import_module('modules-plugable.knowledge.label.status.labels.Status').Label_Status
task_identifier = import_module('modules-plugable.management.task.services.task_identifier')
_m_plan_key = import_module('modules-plugable.knowledge.documentation.plan.primitive.plan_key')
PlanKey = _m_plan_key.PlanKey
_m_plan_text = import_module('modules-plugable.knowledge.documentation.plan.services.plan_text')
status_word = _m_plan_text.status_word
project_root = import_module('modules-plugable.management.task.services.task_location').project_root
project_by_path = import_module('modules.computer.software.services.project_find').project_by_path
project_by_name = import_module('modules.computer.software.services.project_find').project_by_name
ProjectPath = import_module('modules.computer.software.primitive.project_path').ProjectPath
SERVICE_SET_STATUS = import_module('modules-plugable.knowledge.label.status.services.set-status.set_status').SERVICE_SET
SERVICE_READ_STATUS = import_module('modules-plugable.knowledge.label.status.services.read-status.read_status').SERVICE_READ
SERVICE_ATTACH_LABEL = import_module('modules-plugable.knowledge.label.services.attach-label-service.attach_label_service').SERVICE_IDENTIFIER
SERVICE_READ_LABELS = import_module('modules-plugable.knowledge.label.services.read-labels-service.read_labels_service').SERVICE_IDENTIFIER
SERVICE_SET_PRIORITY = import_module('modules-plugable.identity.thing.priority.services.set-priority.set_priority').SERVICE_IDENTIFIER
SERVICE_READ_PRIORITY = import_module('modules-plugable.identity.thing.priority.services.read-priority.read_priority').SERVICE_IDENTIFIER
DEFAULT_PRIORITY_NOTE = '(default lowest)'
NO_STATUS = '(none)'


def status_words() -> tuple[type, ...]:
    return Label_Status.for_document(PLAN.kind)


def registry(services=None):
    if services is not None:
        return services
    return import_module('modules.process.service.composition').process_services()


def thing_id(task_id, project=None) -> str:
    return task_identifier.open(task_id, project)


def typed_thing_id(task_id, project=None) -> str:
    identifier = thing_id(task_id, project)
    folder = project_for(task_id, project)
    if folder is None:
        raise ValueError('typing a Task identifier requires its named project')
    import_module('modules-plugable.management.task.task_type').classify(identifier, folder)
    return identifier


def project_for(task, project: Path | str | None = None) -> Path | None:
    if project is not None:
        text = str(project).strip()
        if text:
            return project_root(project_by_path(text))
    front = task if isinstance(task, dict) else None
    if front is None and not isinstance(task, (str, Path)):
        front = getattr(task, 'front', None)
    if front is None and isinstance(task, str):
        front = import_module('modules-plugable.management.task.services.folder').read_task(task).front
    named = (front or {}).get(PlanKey.PROJECT.key, '').strip()
    if not named:
        return None
    resolve = project_by_path if ProjectPath.written_like(named) else project_by_name
    return project_root(resolve(named))


def _status_key(text: str) -> str:
    line = text.splitlines()[0]
    key = line.split(' status ', 1)[1].split(',', 1)[0].strip()
    if key == NO_STATUS:
        return ''
    return status_word(key)


def read_status_key(task_id: str, project: Any = None, services=None) -> str:
    held = registry(services).get_by_id(SERVICE_READ_STATUS).Invoke(thing=thing_id(task_id, project), project=project)
    return _status_key(held)


def read_labels(task_id: str, project: Any = None, services=None) -> Labels:
    """Read a Task identifier's Labels through the Label domain service."""
    raw = registry(services).get_by_id(SERVICE_READ_LABELS).Invoke(thing=thing_id(task_id, project), project=project)
    lines = tuple(line for line in raw.splitlines() if line.strip())
    labels = tuple(label for line in lines if (label := Label.read(line)) is not None)
    if len(labels) != len(lines):
        raise ValueError(f'Task {task_id} has a Label that the Label service returned but this reader cannot parse')
    return Labels(labels)


def read_status_keys(tasks) -> dict[str, str]:
    """Read each Task's Status through the Status owner service."""
    if not tasks:
        return {}
    thing_id_of = task_identifier.of_folder
    invalid_task_id = Identifier_Error_InvalidValue
    reader = registry().get_by_id(SERVICE_READ_STATUS)
    if reader is None:
        raise RuntimeError('the Status domain Read Status service is not registered')
    answer = {}
    unavailable = set()
    invalid_ids = []
    for task_id, project in tasks:
        if project in unavailable:
            answer[task_id] = ''
            continue
        # records_rows receives these identities from find_tasks, which has
        # already verified the task record; derive the graph identity directly
        # instead of reopening and revalidating its folder for every row.
        try:
            thing = text(thing_id_of(str(task_id)))
        except invalid_task_id:
            invalid_ids.append(str(task_id))
            answer[task_id] = ''
            continue
        try:
            raw = reader.Invoke(thing=thing, project=project)
        except SystemExit:
            unavailable.add(project)
            print(f'warning: task project {project!s} is unavailable; its status label is omitted', file=sys.stderr)
            answer[task_id] = ''
            continue
        answer[task_id] = _status_key(raw)
    if invalid_ids:
        examples = ', '.join(repr(each) for each in invalid_ids[:3])
        extra = f' and {len(invalid_ids) - 3} more' if len(invalid_ids) > 3 else ''
        print(f'warning: status labels omitted for {len(invalid_ids)} task ID(s) that are not supported task IDs: {examples}{extra}', file=sys.stderr)
    return answer


def set_status(task_id, word: str, project: Any = None, only_from: tuple[str, ...] | None = None, services=None) -> None:
    arguments = {'thing': typed_thing_id(task_id, project), 'word': word, 'project': project}
    if only_from is not None:
        arguments['only_from'] = only_from
    registry(services).get_by_id(SERVICE_SET_STATUS).Invoke(**arguments)


def attach_label(task_id, label, project: Any = None, services=None) -> None:
    registry(services).get_by_id(SERVICE_ATTACH_LABEL).Invoke(thing=typed_thing_id(task_id, project), word=str(label), project=project)


def set_priority(task_id: str, value: str | int, project: Any = None, services=None) -> None:
    registry(services).get_by_id(SERVICE_SET_PRIORITY).Invoke(thing=thing_id(task_id, project), word=str(int(value)), project=project)


def read_priority_rank(task_id: str, project: Any = None, services=None) -> int:
    held = registry(services).get_by_id(SERVICE_READ_PRIORITY).Invoke(thing=thing_id(task_id, project), project=project)
    if DEFAULT_PRIORITY_NOTE in held:
        return int(import_module('modules-plugable.identity.thing.priority.primitive.rank').Priority_Rank.of_absent())
    return int(held.split(' priority ', 1)[1].split()[0])
