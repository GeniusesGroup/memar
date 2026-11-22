#!/usr/bin/env python3
# For license and copyright information please see the LEGAL file in the code repository
from __future__ import annotations
import hashlib
import re
import uuid
from datetime import datetime, timezone
from importlib import import_module
from pathlib import Path
from machine.console import fail

is_task_folder = import_module('modules-plugable.management.task.services.folder').is_task_folder
has_plan = import_module('modules-plugable.management.task.services.task_memory').has_plan

_SEED = b'memar://modules/identity/thing/id|'
_TASK_ID = re.compile(r'^(\d{8})-T(\d{6})Z-(\d+)$', re.ASCII)


class NotATaskId(ValueError):

    def __init__(self, text: str) -> None:
        self.text = text
        super().__init__(f'not a task id YYYYMMDD-THHMMSSZ-N: {text!r}')


def bytes_of(task_id: str) -> bytes:
    """Deterministic UUIDv7 bytes for a task id text. Task-owned; Thing declares no OfText map."""
    found = _TASK_ID.match(task_id)
    if found is None:
        raise NotATaskId(task_id)
    try:
        moment = datetime.strptime(found[1] + found[2], '%Y%m%d%H%M%S').replace(tzinfo=timezone.utc)
    except ValueError:
        raise NotATaskId(task_id) from None
    stamp = int(moment.timestamp()) * 1000
    random_bits = int.from_bytes(hashlib.sha256(_SEED + task_id.encode('utf-8')).digest()[:10], 'big')
    number = stamp << 80 | 7 << 76 | (random_bits >> 68 & 4095) << 64 | 2 << 62 | random_bits & (1 << 62) - 1
    return number.to_bytes(16, 'big')


def open(task, project=None) -> str:
    name = task.name if isinstance(task, Path) else str(task or '')
    if project is not None and name:
        store = import_module('bundles.memar_adaptor.git.services.task_store')
        facts_name = import_module('modules-plugable.management.task.services.task_files').TASK_FACTS_NAME
        present = facts_name in store.tree(name, Path(project))
    else:
        present = bool(task) and is_task_folder(task) and has_plan(task)
    if not present:
        fail(f'no task {task}')
    return str(uuid.UUID(bytes=bytes_of(name)))
