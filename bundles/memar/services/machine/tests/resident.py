#!/usr/bin/env python3
# For license and copyright information please see the LEGAL file in the code repository

"""Tests for the command's side of the resident process, `machine/resident.py`: how it starts the process.

    python bundles/memar/services/machine/tests/resident.py

The subject is `machine/resident.py`, named for the file that holds it per
[Test Naming](../../../../modules/process/test/rules/test-naming/test-naming.md).
The process it starts is the installed release binary when one is present, otherwise the
declared server program. Nothing here starts a process: the start is patched.
"""
from __future__ import annotations
TIER = 'system'
BUDGET_SECONDS = 30
import subprocess
import sys
import tempfile
import io
import json
import socket
import unittest
import unittest.mock
from importlib import import_module
from pathlib import Path
TESTS = Path(__file__).resolve().parent
TOP = next(p for p in TESTS.parents if (p / 'bundles' / 'memar' / 'manifest.yaml').is_file())
SCRIPTS = TESTS.parent.parent
sys.path.insert(0, str(SCRIPTS))
sys.path.insert(1, str(SCRIPTS.parent.parent.parent))
sys.dont_write_bytecode = True
_m_test_scratch = import_module('modules.process.test.services.test_scratch')
suite_scratch = _m_test_scratch.suite_scratch
import machine.resident as resident
_m_memar_location = import_module('bundles.memar.services.location.memar_location')
_m_release = import_module('bundles.memar.targets.python.release')

class Start(unittest.TestCase):

    def test_an_installed_old_gateway_is_drained_before_a_new_request(self) -> None:
        old = {'port': 1234, 'token': 'capability', 'release': 'old', 'gateway': True}
        sent = []

        class Connection:
            def __enter__(self):
                return self
            def __exit__(self, *args):
                return False
            def settimeout(self, timeout):
                pass
            def sendall(self, payload):
                sent.append(json.loads(payload))
            def makefile(self, mode):
                return io.BytesIO(b'{"stopped":true}\n')

        with (unittest.mock.patch.object(resident, 'state_of', return_value=old),
              unittest.mock.patch.object(resident, 'current_release', return_value='new'),
              unittest.mock.patch.object(socket, 'create_connection', return_value=Connection())):
            self.assertIsNone(resident.ask(TOP, {'kind': 'words'}))
        self.assertEqual(sent, [{'token': 'capability', 'stop': True}])

    def test_source_checkout_starts_its_own_server_even_when_an_install_is_registered(self) -> None:
        entry = TOP / 'bundles' / 'memar' / 'memar'
        with unittest.mock.patch.object(resident, '_application_top', return_value=Path('registered-install')):
            self.assertEqual(resident.server_command(TOP), (sys.executable, str(entry), '--resident'))

    def test_source_runs_keep_the_checkout_state_folder(self) -> None:
        with tempfile.TemporaryDirectory(dir=suite_scratch()) as scratch:
            env_location = import_module('machine.env_location')
            with unittest.mock.patch.object(resident.sys, 'frozen', False, create=True), unittest.mock.patch.object(env_location, 'resolve_memar_app', side_effect=SystemExit):
                self.assertEqual(resident.folder(Path(scratch)), Path(scratch) / 'temp' / 'resident')

    def test_application_root_uses_the_shared_installed_state_folder(self) -> None:
        with tempfile.TemporaryDirectory(dir=suite_scratch()) as scratch:
            app = Path(scratch) / 'installed'
            app.mkdir()
            (app / 'current').write_text('release-1', encoding='utf-8')
            with unittest.mock.patch.object(resident.sys, 'frozen', False, create=True), unittest.mock.patch.object(resident, '_application_top', return_value=app):
                self.assertEqual(resident.folder(app), app / '.resident')

    def test_frozen_releases_share_resident_state_under_the_installed_root(self) -> None:
        with tempfile.TemporaryDirectory(dir=suite_scratch()) as scratch:
            root = Path(scratch) / 'installed'
            root.mkdir()
            with unittest.mock.patch.object(resident.sys, 'frozen', True, create=True), unittest.mock.patch.object(resident, '_application_top', return_value=root):
                first = resident.folder(Path(scratch))
                second = resident.folder(Path(scratch))
            self.assertEqual(first, root / '.resident')
            self.assertEqual(first, second)

    def test_explicit_state_folder_overrides_release_identity(self) -> None:
        with tempfile.TemporaryDirectory(dir=suite_scratch()) as scratch:
            explicit = Path(scratch) / 'explicit-state'
            with unittest.mock.patch.dict(resident.os.environ, {'MEMAR_SERVER_STATE': str(explicit)}), unittest.mock.patch.object(resident.sys, 'frozen', True, create=True), unittest.mock.patch.object(resident.sys, 'executable', str(Path(scratch) / 'release' / 'Memar.exe')):
                self.assertEqual(resident.folder(Path(scratch)), explicit)

    def test_state_lookup_never_falls_back_to_the_removed_bin_layout(self) -> None:
        with tempfile.TemporaryDirectory(dir=suite_scratch()) as scratch:
            app = Path(scratch) / 'installed'
            current = app / 'release-1'
            current.mkdir(parents=True)
            (app / 'current').write_text('release-1', encoding='utf-8')
            legacy = app / 'bin' / '.resident'
            legacy.mkdir(parents=True)
            (legacy / 'state.json').write_text('{"port": 1234, "token": "legacy"}', encoding='utf-8')
            with unittest.mock.patch.object(resident.sys, 'frozen', False, create=True), unittest.mock.patch.object(resident, '_application_top', return_value=app):
                self.assertIsNone(resident.state_of(app))

    def test_wait_retries_after_a_failed_or_stale_start(self) -> None:
        ready = {'gateway': True, 'release': 'active'}
        with unittest.mock.patch.object(resident, 'state_of', side_effect=[None, ready]), unittest.mock.patch.object(resident, 'current_release', return_value='active'), unittest.mock.patch.object(resident, 'ask', return_value={'pid': 1}), unittest.mock.patch.object(resident, 'start') as start:
            self.assertTrue(resident.await_server(Path('project')))
        self.assertEqual(start.call_count, 1)

    def test_a_gateway_from_an_old_release_is_replaced(self) -> None:
        old = {'gateway': True, 'release': 'old'}
        new = {'gateway': True, 'release': 'current'}
        with unittest.mock.patch.object(resident, 'state_of', side_effect=[old, new]), unittest.mock.patch.object(resident, 'current_release', return_value='current'), unittest.mock.patch.object(resident, 'ask', side_effect=[{'pid': 1}, {'stopping': True}, None, {'pid': 2}]) as ask, unittest.mock.patch.object(resident, 'start') as start:
            self.assertTrue(resident.await_gateway(Path('project')))
        self.assertEqual(start.call_count, 1)
        self.assertTrue(any(call.args[1].get('stop') for call in ask.call_args_list))

    def test_the_process_started_is_the_program_with_the_verb_detached(self) -> None:
        with tempfile.TemporaryDirectory(dir=suite_scratch()) as scratch:
            with unittest.mock.patch.object(resident, 'server_command', return_value=('the-program', 'entry')), unittest.mock.patch.object(resident, 'ask', side_effect=[None, {'pid': 1}]), unittest.mock.patch.object(subprocess, 'Popen') as popen:
                resident.start(Path(scratch))
        popen.assert_called_once()
        arguments, options = popen.call_args
        self.assertEqual(arguments[0], ['the-program', 'entry'])
        self.assertEqual(options['stdin'], subprocess.DEVNULL)
        self.assertEqual(options['stdout'], subprocess.DEVNULL)
        self.assertEqual(options['stderr'], subprocess.DEVNULL)
        self.assertTrue(options['close_fds'])
        self.assertIn('creationflags' if sys.platform == 'win32' else 'start_new_session', options)

    def test_a_release_binary_is_preferred_over_the_declared_program(self) -> None:
        with tempfile.TemporaryDirectory(dir=suite_scratch()) as scratch:
            root = Path(scratch)
            executable = root / 'old' / _m_release.ARTIFACT_NAME
            executable.parent.mkdir(parents=True)
            executable.write_text('x', encoding='utf-8')
            _m_release.point(root, 'old')
            with unittest.mock.patch.object(resident, '_application_top', return_value=root), unittest.mock.patch.object(resident, 'ask', side_effect=[None, {'pid': 1}]), unittest.mock.patch.object(subprocess, 'Popen') as popen:
                resident.start(Path(scratch))
        self.assertEqual(popen.call_args[0][0], [str(executable), '--resident'])

    def test_nothing_of_the_checkout_is_named_by_the_module(self) -> None:
        for name in ('BOOT', 'CHECKOUT', 'ROUTER'):
            self.assertFalse(hasattr(resident, name), name)

if __name__ == '__main__':
    unittest.main(verbosity=2)
