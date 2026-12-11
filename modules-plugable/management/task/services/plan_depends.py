#!/usr/bin/env python3
# For license and copyright information please see the LEGAL file in the code repository

from __future__ import annotations
from importlib import import_module
from machine.console import fail

_m_errors = import_module('modules-plugable.management.task.errors.errors')
Task_Error_Changed = _m_errors.Task_Error_Changed
Task_Error_WrittenByPredecessor = _m_errors.Task_Error_WrittenByPredecessor
ATTEMPTS = 5


def set_depends_on(store, project, task, depends_on) -> None:
    if depends_on is None:
        return
    for _ in range(ATTEMPTS):
        _, version = store.read_depends_on(project, task)
        try:
            store.replace_depends_on(project, task, depends_on, version)
            return
        except Task_Error_Changed:
            continue
        except Task_Error_WrittenByPredecessor as refused:
            fail(f'task {task} was written by the module {refused.writer}, which is EndOfLife; its successor is {refused.successor}. Convert this task with {refused.conversion} and ask again')
    fail(f'the depends_on of task {task} kept changing while it was being rewritten, so nothing was written; try again')
