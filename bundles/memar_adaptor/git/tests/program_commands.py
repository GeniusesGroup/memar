#!/usr/bin/env python3
# For license and copyright information please see the LEGAL file in the code repository
from __future__ import annotations
TIER = 'system'
BUDGET_SECONDS = 30
import shlex
import subprocess
import sys
import tempfile
import unittest
import unittest.mock
from importlib import import_module
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from _scratch import bundle

PROGRAM = ('the-program', 'entry')

class TheProgramItselfIsStarted(unittest.TestCase):

    def test_the_server_call_runs_the_program_with_the_arguments(self) -> None:
        tasks = bundle('services._tasks')
        done = subprocess.CompletedProcess([], 0, '', '')
        with unittest.mock.patch.object(tasks, 'program', return_value=PROGRAM, create=True), unittest.mock.patch.object(subprocess, 'run', return_value=done) as run:
            tasks.server(['git', 'show-task-records'])
        self.assertEqual(run.call_args[0][0], [*PROGRAM, 'git', 'show-task-records'])

    def test_the_command_told_to_a_person_is_the_program_with_the_verb(self) -> None:
        lock = bundle('services._lock')
        with unittest.mock.patch.object(lock, 'program', return_value=PROGRAM, create=True):
            said = lock.this_command('reindex', '--repository', 'x')
        self.assertIn('the-program', said)
        self.assertIn('entry', said)
        self.assertTrue(said.endswith('git reindex --repository x'))

    def test_the_record_call_runs_the_program_with_the_git_record_verb(self) -> None:
        branch = bundle('services.branch')
        done = subprocess.CompletedProcess([], 0, b'abc', b'')
        with tempfile.TemporaryDirectory() as folder, unittest.mock.patch.object(branch, 'program', return_value=PROGRAM, create=True), unittest.mock.patch.object(subprocess, 'run', return_value=done) as run:
            branch.record(Path('project'), {'a/b.md': Path('src')}, ['a'], 'message', Path(folder))
        argv = run.call_args[0][0]
        self.assertEqual(argv[:4], [*PROGRAM, 'git', 'record'])
        for flag in ('--repository', '--branch', '--manifest', '-F', '--replace-file'):
            self.assertIn(flag, argv)

    def test_the_record_verb_is_one_of_the_router_verbs_with_its_arguments(self) -> None:
        done = subprocess.run([sys.executable, str(Path(__file__).resolve().parents[2] / 'cli' / 'memar'), 'git', 'record', '--help'], capture_output=True, text=True, encoding='utf-8', errors='replace')
        self.assertEqual(done.returncode, 0, done.stderr)
        for flag in ('--repository', '--branch', '--manifest', '-F', '--replace-file'):
            self.assertIn(flag, done.stdout)

    def test_the_record_verb_is_not_listed_for_a_person(self) -> None:
        done = subprocess.run([sys.executable, str(Path(__file__).resolve().parents[2] / 'cli' / 'memar'), 'git', '--help'], capture_output=True, text=True, encoding='utf-8', errors='replace')
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assertNotRegex(done.stdout, r'(?m)^\s+record')

    def test_no_path_of_the_checkout_is_kept_by_either(self) -> None:
        for name in ('services._tasks', 'services._lock'):
            self.assertFalse(hasattr(bundle(name), 'ROUTER'), name)

if __name__ == '__main__':
    unittest.main(verbosity=2)
