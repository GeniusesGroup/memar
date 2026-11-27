#!/usr/bin/env python3
# For license and copyright information please see the LEGAL file in the code repository

"""Tests for the one variable that says where Memar lives: read it, write it, resolve it.

    python bundles/memar/services/machine/tests/env_location.py

The subject is `machine/env_location.py`, named for the file that holds it per
[Test Naming](../../../../modules/process/test/rules/test-naming/test-naming.md),
in the `tests/` folder of the shelf that owns it per
[Test Placement](../../../../modules/process/test/rules/test-placement/test-placement.md).

A check of a file this suite does not own belongs beside the file that owns it,
not here: what the installer does with these answers is pinned in
`bundles/memar/services/install/tests/install.py`.
Nothing here writes to the machine — the platform's own record is read but never
written, and every folder a run reaches is a scratch folder removed again.

Usage is the interface. Do not duplicate these recipes as prose catalogs.
"""
from __future__ import annotations
BUDGET_SECONDS = 30
import contextlib
import io
import os
import sys
import tempfile
import unittest
import unittest.mock
from pathlib import Path
TESTS = Path(__file__).resolve().parent
TOP = next(p for p in TESTS.parents if (p / 'modules-plugable').is_dir() and (p / 'bundles').is_dir())
SCRIPTS = TESTS.parent.parent
CHECKOUT = SCRIPTS.parent.parent
sys.path.insert(0, str(TOP))
sys.path.insert(1, str(SCRIPTS))
from importlib import import_module
_m_test_scratch = import_module('modules.process.test.services.test_scratch')
suite_scratch = _m_test_scratch.suite_scratch
sys.dont_write_bytecode = True
import machine.env_location as location
REPO_VARIABLE = location.REPO_VARIABLE

class RecordOverTask(unittest.TestCase):
    """The record is the value; the process environment is a cache of it."""

    def setUp(self) -> None:
        self.saved = os.environ.get(REPO_VARIABLE)
        self.saved_notice = location.NOTICE_REPORTED
        self.saved_persisted = location.persisted_value
        location.NOTICE_REPORTED = False

    def tearDown(self) -> None:
        if self.saved is None:
            os.environ.pop(REPO_VARIABLE, None)
        else:
            os.environ[REPO_VARIABLE] = self.saved
        location.NOTICE_REPORTED = self.saved_notice
        location.persisted_value = self.saved_persisted

    def ask(self, record: str, task: str) -> str:
        """What a program sees when the record holds RECORD and its own copy holds TASK."""
        location.persisted_value = lambda variable=location.REPO_VARIABLE: record
        if task:
            os.environ[REPO_VARIABLE] = task
        else:
            os.environ.pop(REPO_VARIABLE, None)
        with contextlib.redirect_stdout(io.StringIO()):
            return location.recorded_repo_value()

    def test_the_record_answers_when_the_task_reads_nothing(self):
        self.assertEqual(self.ask('C:\\Users\\you\\Memar', ''), 'C:\\Users\\you\\Memar')

    def test_the_record_answers_when_the_task_holds_another_value(self):
        self.assertEqual(self.ask('C:\\Users\\you\\Memar', 'D:\\elsewhere'), 'C:\\Users\\you\\Memar')

    def test_the_task_answers_when_the_record_is_silent(self):
        self.assertEqual(self.ask('', 'D:\\elsewhere'), 'D:\\elsewhere')

    def test_a_stale_task_is_reported_rather_than_ignored(self):
        location.persisted_value = lambda variable=location.REPO_VARIABLE: 'C:\\Users\\you\\Memar'
        os.environ.pop(REPO_VARIABLE, None)
        printed = io.StringIO()
        with contextlib.redirect_stdout(printed):
            location.recorded_repo_value()
        text = printed.getvalue()
        self.assertIn('disagrees with the record', text)
        self.assertIn('the record is used', text)
        self.assertIn('C:\\Users\\you\\Memar', text)
        self.assertIn('unset', text)

    def test_a_stale_task_is_reported_once_not_once_per_read(self):
        location.persisted_value = lambda variable=location.REPO_VARIABLE: 'C:\\Users\\you\\Memar'
        os.environ.pop(REPO_VARIABLE, None)
        printed = io.StringIO()
        with contextlib.redirect_stdout(printed):
            for _ in range(3):
                location.recorded_repo_value()
        self.assertEqual(printed.getvalue().count('disagrees with the record'), 1)

    def test_a_task_that_agrees_with_the_record_says_nothing(self):
        location.persisted_value = lambda variable=location.REPO_VARIABLE: 'C:\\Users\\you\\Memar'
        os.environ[REPO_VARIABLE] = 'C:\\Users\\you\\Memar'
        printed = io.StringIO()
        with contextlib.redirect_stdout(printed):
            location.recorded_repo_value()
        self.assertEqual(printed.getvalue(), '')

    def test_a_task_only_value_is_not_reported_as_stale(self):
        location.persisted_value = lambda variable=location.REPO_VARIABLE: ''
        os.environ[REPO_VARIABLE] = 'D:\\elsewhere'
        printed = io.StringIO()
        with contextlib.redirect_stdout(printed):
            location.recorded_repo_value()
        self.assertEqual(printed.getvalue(), '')

    def test_record_lookup_reads_the_invocation_environment_when_supplied(self):
        location.persisted_value = lambda variable=location.REPO_VARIABLE: ''
        os.environ[REPO_VARIABLE] = 'C:\\server\\Memar'
        with contextlib.redirect_stdout(io.StringIO()):
            self.assertEqual(location.recorded_repo_value({REPO_VARIABLE: 'D:\\request\\Memar'}), 'D:\\request\\Memar')

class ProfileRoundTrip(unittest.TestCase):
    """What writes the record on POSIX is what reads it back."""

    def setUp(self) -> None:
        self.scratch = tempfile.TemporaryDirectory(dir=suite_scratch())
        self.addCleanup(self.scratch.cleanup)
        self.profile = Path(self.scratch.name) / '.bashrc'
        saved = location.shell_profile
        location.shell_profile = lambda: self.profile
        self.addCleanup(setattr, location, 'shell_profile', saved)

    def ask(self) -> str:
        return location.profile_value()

    def test_what_written_is_what_read(self):
        location.write_profile_variable('/home/you/Memar')
        self.assertEqual(self.ask(), '/home/you/Memar')

    def test_rewriting_replaces_the_value_rather_than_appending_a_second(self):
        location.write_profile_variable('/home/you/Memar')
        location.write_profile_variable('/home/you/Other')
        self.assertEqual(self.ask(), '/home/you/Other')
        self.assertEqual(self.profile.read_text(encoding='utf-8').count(f'export {REPO_VARIABLE}='), 1)

    def test_a_value_written_by_hand_is_read_too(self):
        self.profile.write_text(f'# a line\nexport {REPO_VARIABLE}="/home/you/Memar"\n', encoding='utf-8')
        self.assertEqual(self.ask(), '/home/you/Memar')

    def test_a_commented_assignment_is_not_a_value(self):
        self.profile.write_text(f'# export {REPO_VARIABLE}="/home/you/Memar"\n', encoding='utf-8')
        self.assertEqual(self.ask(), '')

    def test_the_last_assignment_is_the_one_a_new_shell_gets(self):
        self.profile.write_text(f'export {REPO_VARIABLE}="/home/you/First"\nexport {REPO_VARIABLE}="/home/you/Memar"\n', encoding='utf-8')
        self.assertEqual(self.ask(), '/home/you/Memar')

    def test_a_profile_that_is_not_there_reads_as_nothing(self):
        self.profile.unlink(missing_ok=True)
        self.assertEqual(self.ask(), '')

class RecordReadWrite(unittest.TestCase):
    """The Windows pair names one key, not two."""

    def test_read_and_write_name_the_same_key(self):
        self.assertEqual(location.REPO_VARIABLE, 'MEMAR_REPO')
        self.assertEqual(location.APP_VARIABLE, 'MEMAR_APP')
        self.assertEqual(location.WINDOWS_ENVIRONMENT_KEY, 'Environment')
        for function in (location.user_environment_value, location.write_user_variable):
            self.assertIn('variable', function.__code__.co_varnames, function.__name__)

    def test_installed_app_uses_memar_app_and_ignores_a_conflicting_process_copy(self):
        with tempfile.TemporaryDirectory(dir=suite_scratch()) as scratch:
            root = Path(scratch)
            old = root / 'old-application'
            old.mkdir()
            with unittest.mock.patch.object(location, 'persisted_value', side_effect=lambda variable=location.REPO_VARIABLE: str(root) if variable == location.APP_VARIABLE else ''), unittest.mock.patch.dict(os.environ, {location.APP_VARIABLE: str(old)}):
                self.assertEqual(location.resolve_memar_app(), root)

    def test_generic_environment_cleanup_cannot_remove_location_variables(self):
        with self.assertRaises(ValueError):
            location.remove_user_variable(location.APP_VARIABLE)

    def test_the_windows_read_finds_what_the_registry_actually_holds(self):
        if os.name != 'nt':
            self.skipTest('the registry-backed user environment is a Windows record')
        import winreg
        try:
            with winreg.OpenKey(winreg.HKEY_CURRENT_USER, 'Environment', 0, winreg.KEY_QUERY_VALUE) as key:
                expected, _ = winreg.QueryValueEx(key, location.APP_VARIABLE)
        except OSError:
            self.skipTest('this machine records no MEMAR_APP')
        self.assertEqual(location.user_environment_value(location.APP_VARIABLE), location.expand_recorded(str(expected)))

    def test_the_windows_read_expands_what_the_windows_write_can_hold(self):
        self.assertEqual(location.expand_recorded('%USERPROFILE%\\Memar'), str(Path.home() / 'Memar'))

    def test_the_read_asks_the_platform_the_write_uses(self):
        answered = []

        def registry(variable=location.REPO_VARIABLE) -> str:
            answered.append('registry')
            return 'C:\\Users\\you\\Memar'

        def profile(variable=location.REPO_VARIABLE) -> str:
            answered.append('profile')
            return '/home/you/Memar'
        saved_registry = location.user_environment_value
        saved_profile = location.profile_value
        location.user_environment_value = registry
        location.profile_value = profile
        self.addCleanup(setattr, location, 'user_environment_value', saved_registry)
        self.addCleanup(setattr, location, 'profile_value', saved_profile)
        with unittest.mock.patch.object(os, 'name', 'nt'):
            self.assertEqual(location.persisted_value(), 'C:\\Users\\you\\Memar')
        with unittest.mock.patch.object(os, 'name', 'posix'):
            self.assertEqual(location.persisted_value(), '/home/you/Memar')
        self.assertEqual(answered, ['registry', 'profile'])
if __name__ == '__main__':
    unittest.main(verbosity=2)
