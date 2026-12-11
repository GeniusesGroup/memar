#!/usr/bin/env python3
# For license and copyright information please see the LEGAL file in the code repository

"""Tests for the Task Depends_on fact writer in `modules-plugable/management/task/services/plan_depends.py`.

    python modules-plugable/management/task/tests/plan_depends.py
"""
from __future__ import annotations
from importlib import import_module
import sys
import unittest
from pathlib import Path

TESTS = Path(__file__).resolve().parent
REPOSITORY = next(path for path in TESTS.parents if (path / 'modules-plugable').is_dir() and (path / 'bundles').is_dir())
SCRIPTS = REPOSITORY / 'bundles' / 'memar'
sys.path.insert(0, str(SCRIPTS))
sys.path.insert(1, str(SCRIPTS.parent.parent))
sys.dont_write_bytecode = True
BUDGET_SECONDS = 20

errors = import_module('modules-plugable.management.task.errors.errors')
plan_depends = import_module('modules-plugable.management.task.services.plan_depends')


class ConcurrentStore:

    def __init__(self) -> None:
        self.version = 0
        self.reads = 0
        self.writes = []

    def read_depends_on(self, project, task):
        self.reads += 1
        return (('old',), str(self.version))

    def replace_depends_on(self, project, task, value, expected):
        if self.version == 0:
            self.version = 1
            raise errors.Task_Error_Changed()
        if expected != str(self.version):
            raise errors.Task_Error_Changed()
        self.writes.append((project, task, value, expected))


class Retry(unittest.TestCase):

    def test_a_concurrent_change_causes_a_fresh_read_before_retrying(self) -> None:
        store = ConcurrentStore()
        plan_depends.set_depends_on(store, 'project', 'task-id', ('new',))
        self.assertEqual(store.reads, 2)
        self.assertEqual(store.writes, [('project', 'task-id', ('new',), '1')])


class Boundary(unittest.TestCase):

    def test_the_single_caller_retry_helper_is_not_a_task_service(self) -> None:
        helper = REPOSITORY / 'modules-plugable' / 'management' / 'task' / 'services' / 'fact_retry.py'
        manifest = (REPOSITORY / 'bundles' / 'memar' / 'manifest.yaml').read_text(encoding='utf-8')
        self.assertFalse(helper.exists())
        self.assertNotIn('modules-plugable.management.task.services.fact_retry', manifest)
        source = Path(plan_depends.__file__).read_text(encoding='utf-8')
        self.assertNotIn('services.fact_retry', source)


if __name__ == '__main__':
    unittest.main()
