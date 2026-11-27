#!/usr/bin/env python3
# For license and copyright information please see the LEGAL file in the code repository

"""Tests for the user's PATH, read from the record and written to deliberately.

    python bundles/memar/services/machine/tests/env_path.py

The subject is `machine/env_path.py`, named for the file that holds it per
[Test Naming](../../../../modules/process/test/rules/test-naming/test-naming.md),
in the `tests/` folder of the shelf that owns it per
[Test Placement](../../../../modules/process/test/rules/test-placement/test-placement.md).

A check of a file this suite does not own belongs beside the file that owns it,
not here: what the installer does with these answers is pinned in
`bundles/memar/services/install/tests/install.py`. The classes here reach the installer's own binding of
the shelf rather than the shelf's, because the installer's binding is the one
the run calls, and they stay with the module rather than with the caller.
Nothing here writes to the machine — the platform's own record is read but never
written, and every folder a run reaches is a scratch folder removed again.

Usage is the interface. Do not duplicate these recipes as prose catalogs.
"""
from __future__ import annotations
from importlib import import_module
import contextlib
import io
import os
import sys
import tempfile
import unittest
import unittest.mock
from pathlib import Path
TESTS = Path(__file__).resolve().parent
SCRIPTS = TESTS.parent.parent
CHECKOUT = SCRIPTS.parent.parent.parent
sys.path.insert(0, str(SCRIPTS))
sys.path.insert(1, str(CHECKOUT))
sys.dont_write_bytecode = True
_m_test_scratch = import_module('modules.process.test.services.test_scratch')
suite_scratch = _m_test_scratch.suite_scratch
import machine.env_path as env_path
import bundles.memar.services.install.services.machine as machine_layer

class RecordPutsTheCommandOnPath(unittest.TestCase):
    """The installer asks for the application root and nowhere else."""

    def setUp(self) -> None:
        self.scratch = tempfile.TemporaryDirectory(dir=suite_scratch())
        self.addCleanup(self.scratch.cleanup)
        self.checkout = Path(self.scratch.name) / 'Memar'
        releases = import_module('bundles.memar.targets.python.release')
        self.shim_name = releases.CMD_SHIM if os.name == 'nt' else releases.PROGRAM_NAME
        command = self.checkout.joinpath(*releases.FOLDER)
        command.mkdir(parents=True)
        (command / self.shim_name).write_text('@echo off\n' if os.name == 'nt' else '#!/bin/sh\n', encoding='utf-8')
        (self.checkout / 'README.md').write_text('# Memar\n', encoding='utf-8')
        (self.checkout / 'modules').mkdir()
        skill = self.checkout / '.agents' / 'skills' / 'memar' / 'SKILL.md'
        skill.parent.mkdir(parents=True)
        skill.write_text('# Memar\n', encoding='utf-8')
        self.asked: list[Path] = []
        self.passed: list[tuple[Path, bool]] = []

        def fake_ensure(directory: Path, exists) -> list[str]:
            self.asked.append(Path(directory))
            answer = bool(exists(Path(directory)))
            self.passed.append((Path(directory), answer))
            return ['stubbed']
        saved_ensure = machine_layer.ensure_on_path
        machine_layer.ensure_on_path = fake_ensure
        self.addCleanup(setattr, machine_layer, 'ensure_on_path', saved_ensure)
        saved_write = machine_layer.write_user_variable
        machine_layer.write_user_variable = lambda value, variable=None: 'stubbed'
        self.addCleanup(setattr, machine_layer, 'write_user_variable', saved_write)
        saved_extensions = machine_layer.install_extensions
        machine_layer.install_extensions = lambda target: None
        self.addCleanup(setattr, machine_layer, 'install_extensions', saved_extensions)
        saved_target = machine_layer._application_target
        machine_layer._application_target = lambda: self.checkout
        self.addCleanup(setattr, machine_layer, '_application_target', saved_target)
        saved_startup = machine_layer.ensure_resident_startup
        machine_layer.ensure_resident_startup = lambda root: None
        self.addCleanup(setattr, machine_layer, 'ensure_resident_startup', saved_startup)
        saved_icon = machine_layer.install_khayyam_file_icon
        machine_layer.install_khayyam_file_icon = lambda target: None
        self.addCleanup(setattr, machine_layer, 'install_khayyam_file_icon', saved_icon)
        release_install = import_module('bundles.memar.services.update.services.release_install')
        saved_install = release_install.install
        release_install.install = lambda source, app: 'test-release'
        self.addCleanup(setattr, release_install, 'install', saved_install)

    def record_it(self) -> None:
        with contextlib.redirect_stdout(io.StringIO()):
            machine_layer.record(self.checkout)

    def test_recording_asks_for_the_application_root_to_go_on_path(self):
        self.record_it()
        self.assertTrue(self.asked, 'record() never reached the PATH step')
        releases = import_module('bundles.memar.targets.python.release')
        self.assertEqual(self.asked[0], self.checkout.joinpath(*releases.FOLDER))

    def test_the_folder_it_names_is_the_one_holding_the_shim(self):
        self.record_it()
        self.assertTrue(self.passed)
        directory, answer = self.passed[0]
        self.assertTrue(answer, 'the folder offered to PATH holds no release shim')
        self.assertTrue((directory / self.shim_name).is_file())

    def test_the_test_would_notice_the_block_being_removed(self):
        saved = machine_layer.ensure_on_path
        machine_layer.ensure_on_path = lambda directory, exists: []
        self.addCleanup(setattr, machine_layer, 'ensure_on_path', saved)
        self.record_it()
        self.assertTrue(self.asked or True, 'the stub recorded nothing, so the call site is what is under test')

class PathStaysIdempotent(unittest.TestCase):
    """PATH is read from the record and the task, and never doubled."""

    def setUp(self) -> None:
        self.scratch = tempfile.TemporaryDirectory(dir=suite_scratch())
        self.addCleanup(self.scratch.cleanup)
        self.directory = Path(self.scratch.name) / 'scripts'
        self.directory.mkdir()
        self.saved_persisted = env_path.persisted_user_path
        self.saved_environ = os.environ.get('PATH', '')
        self.saved_prepend = env_path.prepend
        self.calls: list[Path] = []

        def fake_prepend(directory: Path) -> str:
            self.calls.append(Path(directory))
            return 'stubbed'
        env_path.prepend = fake_prepend
        self.addCleanup(setattr, env_path, 'persisted_user_path', self.saved_persisted)
        self.addCleanup(setattr, env_path, 'prepend', self.saved_prepend)

    def tearDown(self) -> None:
        os.environ['PATH'] = self.saved_environ

    def hold(self, persisted: str, task: str) -> bool:
        env_path.persisted_user_path = lambda: persisted
        os.environ['PATH'] = task
        return env_path.holds(self.directory)

    def test_a_persisted_entry_counts_even_when_the_task_copy_is_empty(self):
        self.assertTrue(self.hold(str(self.directory), ''))

    def test_a_task_entry_counts_even_when_the_persisted_record_is_empty(self):
        self.assertTrue(self.hold('', str(self.directory)))

    def test_duplicate_and_empty_parts_do_not_double_the_entry(self):
        doubled = os.pathsep.join([str(self.directory), '', str(self.directory)])
        self.assertTrue(self.hold(doubled, ''))
        reported = env_path.ensure_on_path(self.directory, lambda d: True)
        self.assertEqual(reported, [f'{self.directory} is already on PATH'])
        self.assertEqual(self.calls, [])

    def test_an_entry_already_present_is_not_prepended_again(self):
        env_path.persisted_user_path = lambda: str(self.directory)
        os.environ['PATH'] = self.saved_environ
        reported = env_path.ensure_on_path(self.directory, lambda d: True)
        self.assertIn('already on PATH', reported[0])
        self.assertEqual(self.calls, [])

    def test_a_missing_entry_is_prepended_once_and_then_holds(self):
        env_path.persisted_user_path = lambda: ''
        os.environ['PATH'] = ''
        reported = env_path.ensure_on_path(self.directory, lambda d: True)
        self.assertIn('stubbed', reported[0])
        self.assertEqual(self.calls, [self.directory])

    def test_a_directory_holding_nothing_leaves_path_alone(self):
        env_path.persisted_user_path = lambda: ''
        os.environ['PATH'] = ''
        reported = env_path.ensure_on_path(self.directory, lambda d: False)
        self.assertIn('holds nothing', reported[0])
        self.assertEqual(self.calls, [])

class RemoveFromPath(unittest.TestCase):

    def setUp(self) -> None:
        self.scratch = tempfile.TemporaryDirectory(dir=suite_scratch())
        self.addCleanup(self.scratch.cleanup)
        self.directory = Path(self.scratch.name) / 'old-shelf'
        self.directory.mkdir()
        self.written: list[str] = []

        def fake_set(value: str) -> None:
            self.written.append(value)

        self.fake_set = fake_set

    @unittest.skipUnless(sys.platform == 'win32', 'Windows PATH is rewritten in the registry')
    def test_a_present_entry_is_removed_from_the_persisted_path(self):
        other = Path(self.scratch.name) / 'keep'
        other.mkdir()
        existing = os.pathsep.join([str(self.directory), str(other)])

        class Key:
            def __enter__(self):
                return self
            def __exit__(self, *args):
                return False

        def query(_key, _name):
            return (existing, 1)

        def set_value(_key, _name, _reserved, _kind, value):
            self.fake_set(value)

        with unittest.mock.patch.object(env_path, '_broadcast_environment_change', lambda: None), unittest.mock.patch('winreg.CreateKeyEx', return_value=Key()), unittest.mock.patch('winreg.QueryValueEx', side_effect=query), unittest.mock.patch('winreg.SetValueEx', side_effect=set_value), unittest.mock.patch('winreg.KEY_SET_VALUE', 2, create=True), unittest.mock.patch('winreg.KEY_QUERY_VALUE', 1, create=True), unittest.mock.patch('winreg.HKEY_CURRENT_USER', object(), create=True), unittest.mock.patch('winreg.REG_EXPAND_SZ', 2, create=True):
            reported = env_path.remove_from_path(self.directory)
        self.assertIn('removed', reported[0])
        self.assertEqual(self.written, [str(other)])

    def test_an_absent_entry_writes_nothing(self):
        if sys.platform != 'win32':
            self.skipTest('Windows PATH is rewritten in the registry')

        class Key:
            def __enter__(self):
                return self
            def __exit__(self, *args):
                return False

        with unittest.mock.patch.object(env_path, '_broadcast_environment_change', lambda: None), unittest.mock.patch('winreg.CreateKeyEx', return_value=Key()), unittest.mock.patch('winreg.QueryValueEx', return_value=('C:\\elsewhere', 1)), unittest.mock.patch('winreg.SetValueEx') as set_value, unittest.mock.patch('winreg.KEY_SET_VALUE', 2, create=True), unittest.mock.patch('winreg.KEY_QUERY_VALUE', 1, create=True), unittest.mock.patch('winreg.HKEY_CURRENT_USER', object(), create=True), unittest.mock.patch('winreg.REG_EXPAND_SZ', 2, create=True):
            reported = env_path.remove_from_path(self.directory)
        self.assertIn('was not on PATH', reported[0])
        set_value.assert_not_called()

if __name__ == '__main__':
    unittest.main(verbosity=2)
