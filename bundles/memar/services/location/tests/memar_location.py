#!/usr/bin/env python3
# For license and copyright information please see the LEGAL file in the code repository

"""Tests for where Memar lives on disk in `bundles/memar/services/location/memar_location.py`.

    python bundles/memar/services/location/tests/memar_location.py

The subject is the location surface of `bundles/memar/services/location/memar_location.py`, named for the
file that holds it per
[Test Naming](../../../../../modules/process/test/rules/test-naming/test-naming.md),
in the `tests/` folder of the module that owns it per
[Test Placement](../../../../../modules/process/test/rules/test-placement/test-placement.md).

Nothing here writes to the machine. Roots are patched onto a scratch folder
inside this one; the one test that touches the real checkout only reads
constant properties of it. Task folders are created under a scratch
folder and removed again.

What is pinned, and what each pin is for:

  DefaultLocation    Locks, intents, and task folders default under
                     <memar-repository>/temp/, the ONE scratch root, so they can
                     only ever occupy the ignored temp entry and no ignore
                     rule is owed; an unresolvable root errors rather than
                     guessing.
  TaskDir         A task id names one folder segment under the retired
                     scratch tasks root (never the checkout cwd); create
                     only makes that scratch folder; anything shaped like a
                     path is refused.
  ProjectTasksRegistry
                     The record of project task locations is Memar's own
                     state, a file beside the task folders, and asking
                     where it is creates nothing.
  ProjectsLog        The registry of projects and their names is a file at the
                     root of temp, not inside the tasks folder, and asking
                     where it is creates nothing but the temp folder.

Usage is the interface. Do not duplicate these recipes as prose catalogs.
"""
from __future__ import annotations
import sys
import unittest
import tempfile
from pathlib import Path
TESTS = Path(__file__).resolve().parent
REPO = next(p for p in TESTS.parents if p.name == 'bundles').parent
for folder in (REPO, REPO / 'bundles' / 'memar', REPO / 'bundles' / 'memar' / 'services'):
    if str(folder) not in sys.path:
        sys.path.insert(0, str(folder))
BUDGET_SECONDS = 30
from importlib import import_module
_m_test_scratch = import_module('modules.process.test.services.test_scratch')
suite_scratch = _m_test_scratch.suite_scratch
_m_memar_location = import_module('bundles.memar.services.location.memar_location')
memar_fs = _m_memar_location
import os
import unittest.mock
sys.dont_write_bytecode = True

class DefaultLocation(unittest.TestCase):

    def test_scratch_defaults_under_the_memar_temp_root(self) -> None:
        with tempfile.TemporaryDirectory(dir=suite_scratch()) as scratch:
            fake_root = Path(scratch)
            with unittest.mock.patch.object(memar_fs, 'memar_repository', return_value=fake_root):
                self.assertEqual(memar_fs.scratch_root(), fake_root / memar_fs.TEMP_DIRNAME)

    def test_scratch_falls_back_to_runtime_when_project_temp_is_not_writable(self) -> None:
        with tempfile.TemporaryDirectory(dir=suite_scratch()) as scratch:
            fake_root = Path(scratch)
            fallback = Path(scratch) / 'runtime-scratch'
            with unittest.mock.patch.object(memar_fs, 'memar_repository', return_value=fake_root):
                with unittest.mock.patch.object(memar_fs, '_writable_dir', side_effect=lambda path: path != fake_root / memar_fs.TEMP_DIRNAME):
                    release = import_module('bundles.memar.targets.python.release')
                    with unittest.mock.patch.object(release, 'runtime_scratch', return_value=fallback):
                        self.assertEqual(memar_fs.scratch_root(), fallback)
                        self.assertTrue(fallback.is_dir())

    def test_recorded_repository_wins_over_checkout_discovery(self) -> None:
        with tempfile.TemporaryDirectory(dir=suite_scratch()) as scratch:
            fake_root = Path(scratch)
            with unittest.mock.patch.object(memar_fs, 'recorded_repo_value', return_value=str(fake_root)):
                self.assertEqual(memar_fs.memar_repository(), fake_root)

    def test_working_folder_repository_is_used_when_nothing_is_recorded(self) -> None:
        with unittest.mock.patch.object(memar_fs, 'recorded_repo_value', return_value=''):
            with unittest.mock.patch.object(memar_fs.Path, 'cwd', return_value=REPO):
                self.assertEqual(memar_fs.memar_repository(), REPO)

    def test_repository_resolution_accepts_request_environment_and_working_folder(self) -> None:
        with tempfile.TemporaryDirectory() as folder:
            env = {'MEMAR_REPO': str(REPO)}
            with unittest.mock.patch.object(memar_fs, 'recorded_repo_value', side_effect=lambda environ=None: environ.get('MEMAR_REPO', '')):
                self.assertEqual(memar_fs.memar_repository(Path(folder), environ=env), REPO)

    def test_unresolvable_root_errors_rather_than_guessing(self) -> None:
        with tempfile.TemporaryDirectory(dir=suite_scratch()) as scratch:
            with unittest.mock.patch.object(memar_fs, 'recorded_repo_value', return_value=''):
                with unittest.mock.patch.object(memar_fs, 'enclosing_repository', return_value=None):
                    with unittest.mock.patch.object(memar_fs.Path, 'cwd', return_value=Path(scratch)):
                        with self.assertRaises(SystemExit):
                            memar_fs.memar_repository()

    def test_checkout_root_is_this_checkout(self) -> None:
        self.assertEqual(memar_fs.checkout_root(), REPO)

class TaskDir(unittest.TestCase):

    def test_task_dir_is_one_segment_under_the_tasks_root(self) -> None:
        with tempfile.TemporaryDirectory(dir=suite_scratch()) as scratch:
            fake_root = Path(scratch)
            with unittest.mock.patch.object(memar_fs, 'memar_repository', return_value=fake_root):
                path = memar_fs.task_dir('s-1')
                self.assertEqual(path, memar_fs.tasks_root() / 's-1')
                self.assertEqual(path.parent, fake_root / memar_fs.TEMP_DIRNAME / 'task-store-retired')
                self.assertFalse(path.exists())

    def test_task_dir_creates_only_when_asked(self) -> None:
        with tempfile.TemporaryDirectory(dir=suite_scratch()) as scratch:
            fake_root = Path(scratch)
            with unittest.mock.patch.object(memar_fs, 'memar_repository', return_value=fake_root):
                path = memar_fs.task_dir('s-2', create=True)
                self.assertTrue(path.is_dir())
                self.assertEqual(path, memar_fs.tasks_root() / 's-2')

    def test_task_dir_refuses_anything_shaped_like_a_path(self) -> None:
        with tempfile.TemporaryDirectory(dir=suite_scratch()) as scratch:
            fake_root = Path(scratch)
            with unittest.mock.patch.object(memar_fs, 'memar_repository', return_value=fake_root):
                for bad in ('', '.', '..', 'a/b', 'a\\b'):
                    with self.subTest(bad=bad):
                        with self.assertRaises(SystemExit):
                            memar_fs.task_dir(bad)

    def test_task_dir_create_does_not_land_on_the_checkout_root(self) -> None:
        sid = '20261013T000001Z-1-0'
        leaked = REPO / sid
        self.addCleanup(lambda: __import__('shutil').rmtree(leaked, ignore_errors=True) if leaked.exists() else None)
        if leaked.exists():
            __import__('shutil').rmtree(leaked)
        previous = Path.cwd()
        try:
            os.chdir(REPO)
            path = memar_fs.task_dir(sid, create=True)
            self.assertTrue(path.is_dir())
            self.assertFalse(leaked.exists())
            self.assertEqual(path.name, sid)
            self.assertTrue(str(path.resolve()).startswith(str((REPO / memar_fs.TEMP_DIRNAME).resolve())))
        finally:
            os.chdir(previous)

class ProjectTasksRegistry(unittest.TestCase):

    def test_the_registry_is_memar_state_beside_the_task_folders_and_not_a_task(self) -> None:
        with tempfile.TemporaryDirectory(dir=suite_scratch()) as scratch:
            fake_root = Path(scratch)
            with unittest.mock.patch.object(memar_fs, 'memar_repository', return_value=fake_root):
                registry = memar_fs.project_tasks_registry()
                self.assertEqual(registry, fake_root / '.agents' / 'tasks' / memar_fs.PROJECT_TASKS_NAME)
                self.assertFalse(registry.exists())

class ProjectsLog(unittest.TestCase):

    def test_the_projects_log_is_at_the_root_of_temp_not_inside_tasks(self) -> None:
        with tempfile.TemporaryDirectory(dir=suite_scratch()) as scratch:
            fake_root = Path(scratch)
            with unittest.mock.patch.object(memar_fs, 'memar_repository', return_value=fake_root):
                log = memar_fs.projects_log()
                self.assertEqual(log, fake_root / 'temp' / 'projects.log')
                self.assertFalse(log.exists())
                self.assertFalse((fake_root / '.agents' / 'tasks').exists())
if __name__ == '__main__':
    unittest.main(verbosity=2)
