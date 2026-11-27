#!/usr/bin/env python3
# For license and copyright information please see the LEGAL file in the code repository
from __future__ import annotations
from importlib import import_module
import os
import json
import shutil
import socket
import stat
import subprocess
import sys
import tempfile
import time
import zipfile
import unittest
import unittest.mock
from pathlib import Path
TESTS = Path(__file__).resolve().parent
TOP = next(p for p in TESTS.parents if p.name == 'bundles').parent
sys.path.insert(0, str(TOP / 'bundles' / 'memar' / 'services')); sys.path.insert(1, str(TOP))
sys.dont_write_bytecode = True
BUDGET_SECONDS = 200
release = import_module('bundles.memar.targets.python.release')
errors = import_module('bundles.memar.services.update.errors.errors')

def project_with(*names: str) -> Path:
    project = Path(tempfile.mkdtemp())
    for name in names:
        (project / name).mkdir(parents=True)
    return project

class Pointer(unittest.TestCase):

    def test_none_installed_is_refused(self) -> None:
        with self.assertRaises(errors.NoneInstalled):
            release.current(project_with())

    def test_the_pointer_names_the_release_and_no_listing_is_read(self) -> None:
        project = project_with('20260101T000000Z', '20260202T000000Z')
        release.point(project, '20260101T000000Z')
        self.assertEqual(release.current(project), '20260101T000000Z')

    def test_a_pointer_to_a_release_that_is_not_there_is_refused(self) -> None:
        project = project_with()
        project.mkdir(parents=True, exist_ok=True)
        (project / release.POINTER).write_text('gone\n', encoding='utf-8')
        with self.assertRaises(errors.NoneInstalled):
            release.current(project)

class Install(unittest.TestCase):

    def test_the_pointer_moves_only_after_the_release_starts(self) -> None:
        project = project_with('old')
        release.point(project, 'old')
        order: list[str] = []

        def build(source: Path, releases: Path) -> Path:
            order.append('build')
            made = releases / 'new'
            made.mkdir()
            return made

        def starts(made: Path) -> None:
            order.append(f'starts:{release.current(project)}')

        name = release.install(TOP, project, build=build, starts=starts)
        self.assertEqual((name, release.current(project), order), ('new', 'new', ['build', 'starts:old']))

    def test_a_release_that_does_not_start_leaves_the_pointer_and_the_previous_release(self) -> None:
        project = project_with('old')
        release.point(project, 'old')

        def build(source: Path, releases: Path) -> Path:
            made = releases / 'new'
            made.mkdir()
            return made

        def starts(made: Path) -> None:
            raise errors.DoesNotStart(str(made))

        with self.assertRaises(errors.DoesNotStart):
            release.install(TOP, project, build=build, starts=starts)
        self.assertEqual(release.current(project), 'old')
        self.assertTrue((project / 'old').is_dir())

    def test_a_failed_build_leaves_the_pointer(self) -> None:
        project = project_with('old')
        release.point(project, 'old')

        def build(source: Path, releases: Path) -> Path:
            raise errors.BuildFailed('x')

        with self.assertRaises(errors.BuildFailed):
            release.install(TOP, project, build=build, starts=lambda made: None)
        self.assertEqual(release.current(project), 'old')

class StaleRelease(unittest.TestCase):

    def setUp(self) -> None:
        self.source = Path(tempfile.mkdtemp())
        (self.source / 'bundles' / 'memar').mkdir(parents=True)
        (self.source / 'bundles' / 'memar' / 'manifest.yaml').write_text('modules:\n  - alpha.beta\n  - modules-plugable.a.b\n  - pkg.sub\n  - absent.one\n', encoding='utf-8', newline='\n')
        self.files = {'alpha.beta': self.source / 'alpha' / 'beta.py', 'modules-plugable.a.b': self.source / 'modules-plugable' / 'a' / 'b.py', 'pkg.sub': self.source / 'pkg' / 'sub' / '__init__.py'}
        for each in self.files.values():
            each.parent.mkdir(parents=True, exist_ok=True)
            each.write_text('x = 1\n', encoding='utf-8')
        self.project = project_with('rel')
        release.point(self.project, 'rel')
        self.touch(self.project / 'rel', 2000)
        for each in self.files.values():
            self.touch(each, 1000)

    def touch(self, path: Path, seconds: int) -> None:
        os.utime(path, (seconds, seconds))

    def test_none_installed_is_stale(self) -> None:
        empty = project_with()
        self.assertTrue(release.stale(self.source, empty))
        self.assertEqual(release.stale_why(self.source, empty), 'none installed')

    def test_a_release_newer_than_every_module_file_is_not_stale(self) -> None:
        self.assertFalse(release.stale(self.source, self.project))
        self.assertEqual(release.stale_why(self.source, self.project), '')

    def test_a_newer_module_file_makes_it_stale_and_is_named(self) -> None:
        self.touch(self.files['alpha.beta'], 3000)
        self.assertTrue(release.stale(self.source, self.project))
        why = release.stale_why(self.source, self.project)
        self.assertIn('beta.py', why)
        self.assertIn('rel', why)

    def test_a_hyphenated_module_name_maps_to_its_folder(self) -> None:
        self.touch(self.files['modules-plugable.a.b'], 3000)
        self.assertIn('b.py', release.stale_why(self.source, self.project))

    def test_dynamic_hyphenated_import_source_is_kept_at_its_runtime_path(self) -> None:
        source = self.source / 'modules-plugable' / 'a-b' / 'service.py'
        source.parent.mkdir(parents=True, exist_ok=True)
        source.write_text("imported = True\n", encoding='utf-8')
        with unittest.mock.patch.object(release, 'dynamic_imports', return_value=('modules-plugable.a-b.service',)):
            self.assertIn((source, Path('modules-plugable/a-b')), release.dynamic_source_files(self.source))

    def test_dynamic_imports_includes_plugable_load_targets(self) -> None:
        caller = self.source / 'modules' / 'caller.py'
        target = self.source / 'modules-plugable' / 'knowledge' / 'labels' / 'Label.py'
        caller.parent.mkdir(parents=True, exist_ok=True)
        target.parent.mkdir(parents=True, exist_ok=True)
        caller.write_text("from machine.plugable_import import load as plugable_load\nplugable_load('knowledge.labels.Label')\n", encoding='utf-8')
        target.write_text('value = True\n', encoding='utf-8')
        self.assertIn('modules-plugable.knowledge.labels.Label', release.dynamic_imports(self.source))

    def test_dynamic_source_archive_builds_importable_namespace_parents(self) -> None:
        source = self.source / 'modules-plugable' / 'a-b' / 'service.py'
        source.parent.mkdir(parents=True, exist_ok=True)
        source.write_text("imported = True\n", encoding='utf-8')
        archive = self.source / 'dynamic-sources.zip'
        with unittest.mock.patch.object(release, 'dynamic_imports', return_value=('modules-plugable.a-b.service',)):
            release.write_dynamic_source_archive(self.source, archive)
        with zipfile.ZipFile(archive) as packaged:
            names = set(packaged.namelist())
        self.assertIn('modules-plugable/__init__.py', names)
        self.assertIn('modules-plugable/a-b/__init__.py', names)
        self.assertIn('modules-plugable/a-b/service.py', names)

    def test_a_package_module_is_its_init_file(self) -> None:
        self.touch(self.files['pkg.sub'], 3000)
        self.assertIn('__init__.py', release.stale_why(self.source, self.project))

    def test_a_declared_module_with_no_file_is_ignored(self) -> None:
        self.assertEqual(release.module_file(self.source, 'absent.one'), None)
        self.assertFalse(release.stale(self.source, self.project))

    def test_a_declared_service_alias_is_checked_at_its_bundled_source_path(self) -> None:
        alias = self.source / 'bundles' / 'memar' / 'services' / 'machine' / 'resident.py'
        alias.parent.mkdir(parents=True, exist_ok=True)
        alias.write_text('new = True\n', encoding='utf-8')
        self.touch(alias, 3000)
        manifest = self.source / 'bundles' / 'memar' / 'manifest.yaml'
        manifest.write_text(manifest.read_text(encoding='utf-8') + '  - machine.resident\n', encoding='utf-8')
        self.assertEqual(release.module_file(self.source, 'machine.resident'), alias)
        self.assertIn('resident.py', release.stale_why(self.source, self.project))

    def test_a_file_no_module_declares_does_not_matter(self) -> None:
        other = self.source / 'other.py'
        other.write_text('y = 1\n', encoding='utf-8')
        self.touch(other, 9000)
        self.assertFalse(release.stale(self.source, self.project))

class Shims(unittest.TestCase):

    def install(self, project: Path, name: str) -> None:
        def build(source: Path, releases: Path) -> Path:
            made = releases / name
            made.mkdir()
            return made

        release.install(TOP, project, build=build, starts=lambda made: None)

    def test_install_writes_both_shims_beside_the_pointer(self) -> None:
        project = project_with()
        self.install(project, 'rel-one')
        folder = project
        cmd = (folder / 'memar.cmd').read_bytes().decode('utf-8')
        sh = (folder / 'memar').read_bytes().decode('utf-8')
        self.assertIn('%~dp0current', cmd)
        self.assertIn('%~dp0%MEMAR_RELEASE%\\Memar.exe', cmd)
        self.assertIn('MEMAR_APP', cmd)
        self.assertNotIn('LOCALAPPDATA', cmd)
        self.assertIn('%*', cmd)
        self.assertTrue(sh.startswith('#!/bin/sh\n'))
        self.assertIn('/current', sh)
        self.assertIn('exec ', sh)
        self.assertIn('"$@"', sh)
        self.assertIn('--client', sh)
        self.assertIn('MEMAR_APP', sh)
        self.assertNotIn('XDG_DATA_HOME', sh)
        self.assertNotIn('\r', sh)

    def test_a_pointer_move_changes_what_new_calls_start_and_the_shims_stay_the_same(self) -> None:
        project = project_with()
        self.install(project, 'rel-one')
        folder = project
        before = ((folder / 'memar.cmd').read_bytes(), (folder / 'memar').read_bytes())
        self.assertNotIn(b'rel-one', before[0] + before[1])
        self.assertEqual((folder / release.POINTER).read_text(encoding='utf-8').strip(), 'rel-one')
        self.install(project, 'rel-two')
        self.assertEqual((folder / release.POINTER).read_text(encoding='utf-8').strip(), 'rel-two')
        self.assertEqual(((folder / 'memar.cmd').read_bytes(), (folder / 'memar').read_bytes()), before)

    def test_shims_are_rewritten_on_every_install_and_leave_no_scratch(self) -> None:
        project = project_with()
        self.install(project, 'rel-one')
        folder = project
        (folder / 'memar.cmd').write_text('stale', encoding='utf-8')
        (folder / 'memar').write_text('stale', encoding='utf-8')
        self.install(project, 'rel-two')
        self.assertIn('%*', (folder / 'memar.cmd').read_text(encoding='utf-8'))
        self.assertIn('"$@"', (folder / 'memar').read_text(encoding='utf-8'))
        self.assertEqual(sorted(each.name for each in folder.iterdir() if each.is_file()), ['current', 'memar', 'memar.cmd'])

    @unittest.skipIf(os.name == 'nt', 'the executable bit is not kept on Windows')
    def test_the_posix_shim_is_executable(self) -> None:
        project = project_with()
        self.install(project, 'rel-one')
        self.assertTrue((project / 'memar').stat().st_mode & stat.S_IXUSR)

    def test_a_refused_install_writes_no_shim(self) -> None:
        project = project_with()

        def build(source: Path, releases: Path) -> Path:
            raise errors.BuildFailed('x')

        with self.assertRaises(errors.BuildFailed):
            release.install(TOP, project, build=build, starts=lambda made: None)
        self.assertFalse((project / 'memar.cmd').exists())

class Names(unittest.TestCase):

    def test_a_release_name_is_a_sortable_utc_stamp(self) -> None:
        name = release.release_name()
        self.assertRegex(name, r'^\d{8}T\d{6}Z$')

class ProgramOf(unittest.TestCase):

    def test_none_without_a_current_release(self) -> None:
        self.assertIsNone(release.program_of(project_with()))

    def test_names_the_release_executable_when_present(self) -> None:
        project = project_with('20260101T000000Z')
        release.point(project, '20260101T000000Z')
        exe = project / '20260101T000000Z' / release.EXECUTABLE
        exe.write_text('x', encoding='utf-8')
        self.assertEqual(release.program_of(project), (str(exe), '--client'))
        self.assertEqual(release.server_program_of(project), (str(exe), '--resident'))
        self.assertEqual(release.mcp_program_of(project), (str(exe), '--mcp'))

    def test_process_and_artifact_names_are_separate(self) -> None:
        self.assertEqual(release.ARTIFACT_NAME, 'Memar.exe' if os.name == 'nt' else 'Memar')
        self.assertEqual(release.PROCESS_NAME, 'Memar')

    def test_the_single_artifact_declares_dynamic_client_and_mcp_imports(self) -> None:
        self.assertIn('face_policy', release.FACE_DYNAMIC_IMPORTS)
        self.assertIn('bundles.memar_adaptor.cli.call_names', release.FACE_DYNAMIC_IMPORTS)

class Hardening(unittest.TestCase):

    def test_a_release_that_does_not_start_is_set_aside_under_a_failed_name(self) -> None:
        project = project_with('old')
        release.point(project, 'old')

        def build(source: Path, releases: Path) -> Path:
            made = releases / '20260101T000000Z'
            made.mkdir()
            return made

        def starts(made: Path) -> None:
            raise errors.DoesNotStart(str(made))

        with self.assertRaises(errors.DoesNotStart):
            release.install(TOP, project, build=build, starts=starts)
        folder = project
        self.assertFalse((folder / '20260101T000000Z').exists())
        self.assertTrue((folder / '.failed-20260101T000000Z').is_dir())

    def test_a_second_install_while_one_runs_is_refused(self) -> None:
        project = project_with()
        with release.locked(project):
            with self.assertRaises(errors.ReleaseRefused):
                with release.locked(project):
                    pass
        with release.locked(project):
            pass

    def test_a_build_that_fails_leaves_no_work_folder_and_keeps_its_log(self) -> None:
        project = Path(tempfile.mkdtemp())
        releases = project
        releases.mkdir(parents=True, exist_ok=True)
        (releases / '.build-old').mkdir()
        with unittest.mock.patch.object(release, 'builder', return_value=sys.executable), unittest.mock.patch.object(release.subprocess, 'run', side_effect=release.subprocess.TimeoutExpired('x', 1)):
            with self.assertRaises(errors.BuildFailed):
                release.build(TOP, releases)
        self.assertEqual([path.name for path in releases.iterdir() if path.name.startswith('.build-')], [])

    def test_a_start_that_takes_too_long_is_a_refusal(self) -> None:
        with unittest.mock.patch.object(release.subprocess, 'run', side_effect=release.subprocess.TimeoutExpired('x', 1)):
            with self.assertRaises(errors.DoesNotStart):
                release.starts(Path('anywhere'))

    def test_staleness_is_judged_from_the_build_start_in_the_name(self) -> None:
        import os
        import time
        source = Path(tempfile.mkdtemp())
        bundle = source / 'bundles' / 'memar'
        bundle.mkdir(parents=True)
        (bundle / 'manifest.yaml').write_text('modules:\n  - alpha\n', encoding='utf-8')
        (source / 'alpha.py').write_text('x = 1\n', encoding='utf-8')
        started = time.time() - 100
        os.utime(source / 'alpha.py', (started + 50, started + 50))
        name = time.strftime(release.STAMP, time.gmtime(started))
        project = project_with(name)
        release.point(project, name)
        self.assertIn('alpha.py', release.stale_why(source, project))


class RealBuild(unittest.TestCase):

    def test_one_installed_artifact_routes_cli_and_mcp_in_one_resident_process(self) -> None:
        with tempfile.TemporaryDirectory() as scratch:
            project = Path(scratch) / 'installation'
            name = release.install(TOP, project)
            folder = project / name
            executable = folder / release.ARTIFACT_NAME
            self.assertTrue(executable.is_file())
            self.assertEqual(release.current(project), name)
            environment = {**os.environ, 'MEMAR_APP': str(project), 'MEMAR_REPO': str(TOP),
                           'MEMAR_SERVER_IDLE': '-1', 'MEMAR_RELEASE_MIGRATION_DISABLED': '1'}
            with socket.socket() as reservation:
                reservation.bind(('127.0.0.1', 0))
                environment['MEMAR_MCP_PORT'] = str(reservation.getsockname()[1])
            environment.pop('MEMAR_SERVER', None)
            environment.pop('MEMAR_SERVER_STATE', None)
            server = subprocess.Popen([str(executable), '--resident'], stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, env=environment)
            state_file = project / '.resident' / 'state.json'

            def exchange(request: dict) -> dict | None:
                try:
                    state = json.loads(state_file.read_text(encoding='utf-8'))
                    with socket.create_connection(('127.0.0.1', state['port']), timeout=1) as connection:
                        connection.sendall(json.dumps({'token': state['token'], **request}).encode('utf-8') + b'\n')
                        return json.loads(connection.makefile('rb').readline())
                except (OSError, ValueError, KeyError):
                    return None

            def children(parent: int) -> list[int]:
                if os.name == 'nt':
                    # Windows creates a console host for a console subsystem
                    # executable; it is OS console plumbing, not a Memar worker.
                    found = subprocess.run(['powershell', '-NoProfile', '-Command', f'(Get-CimInstance Win32_Process -Filter "ParentProcessId = {parent}" | Where-Object Name -ne "conhost.exe").ProcessId'], capture_output=True, text=True, timeout=10)
                    self.assertEqual(found.returncode, 0, found.stderr)
                    return [int(line) for line in found.stdout.splitlines() if line.strip().isdigit()]
                result = []
                for candidate in Path('/proc').iterdir():
                    if candidate.name.isdigit():
                        try:
                            stat = (candidate / 'stat').read_text(encoding='utf-8')
                            fields = stat[stat.rfind(')') + 2:].split()
                            if len(fields) > 1 and int(fields[1]) == parent:
                                result.append(int(candidate.name))
                        except (OSError, ValueError):
                            pass
                return result

            def alive(pid: int) -> bool:
                if os.name == 'nt':
                    return subprocess.run(['powershell', '-NoProfile', '-Command', f'if (Get-Process -Id {pid} -ErrorAction SilentlyContinue) {{ exit 0 }} else {{ exit 1 }}'], capture_output=True, timeout=10).returncode == 0
                return Path(f'/proc/{pid}').exists()

            try:
                child_ids = []
                until = time.monotonic() + 30
                ping = None
                while time.monotonic() < until and ping is None:
                    ping = exchange({'ping': True})
                    time.sleep(0.05)
                self.assertIsNotNone(ping, 'the installed resident did not start')
                self.assertEqual(ping['workers'], 0)
                other_folder = Path(scratch) / 'other-working-directory'
                other_folder.mkdir()
                for _ in range(2):
                    done = subprocess.run([str(executable), '--client', 'content_get_section', 'bundles/memar/memar.md', 'Abstract'], cwd=other_folder, env=environment, capture_output=True, timeout=60)
                    self.assertEqual(done.returncode, 0, done.stderr.decode('utf-8', errors='replace'))
                    self.assertIn(b'## Abstract', done.stdout)
                from concurrent.futures import ThreadPoolExecutor
                folders = [Path(scratch) / f'parallel-{number}' for number in range(4)]
                for folder in folders:
                    folder.mkdir()

                def request_from(folder):
                    return subprocess.run([str(executable), '--client', 'content_get_section',
                                           'bundles/memar/memar.md', 'Abstract'], cwd=folder,
                                          env=environment, capture_output=True, timeout=60)

                with ThreadPoolExecutor(max_workers=len(folders)) as pool:
                    concurrent = list(pool.map(request_from, folders))
                for done in concurrent:
                    self.assertEqual(done.returncode, 0, done.stderr.decode('utf-8', errors='replace'))
                    self.assertIn(b'## Abstract', done.stdout)
                self.assertEqual(exchange({'ping': True})['workers'], 0)
                state = json.loads(state_file.read_text(encoding='utf-8'))
                import urllib.request
                http_message = {'jsonrpc': '2.0', 'id': 4, 'method': 'tools/call', 'params': {'name': 'content_get_section', 'arguments': {'file': 'bundles/memar/memar.md', 'heading': 'Abstract'}}}
                http_request = urllib.request.Request(
                    f"http://127.0.0.1:{environment['MEMAR_MCP_PORT']}/mcp",
                    data=json.dumps(http_message).encode('utf-8'),
                    headers={'Content-Type': 'application/json', 'Authorization': f"Bearer {state['token']}"},
                    method='POST',
                )
                with urllib.request.build_opener(urllib.request.ProxyHandler({})).open(http_request, timeout=30) as response:
                    self.assertEqual(response.status, 200)
                    http_reply = json.loads(response.read())
                self.assertEqual(http_reply['id'], 4)
                self.assertFalse(http_reply['result']['isError'])
                self.assertIn('## Abstract', http_reply['result']['content'][0]['text'])
                messages = (
                    {'jsonrpc': '2.0', 'id': 1, 'method': 'initialize', 'params': {'protocolVersion': '2025-06-18', 'capabilities': {}, 'clientInfo': {'name': 'release-check', 'version': '1'}}},
                    {'jsonrpc': '2.0', 'method': 'notifications/initialized'},
                    {'jsonrpc': '2.0', 'id': 2, 'method': 'tools/list', 'params': {}},
                    {'jsonrpc': '2.0', 'id': 3, 'method': 'tools/call', 'params': {'name': 'content_get_section', 'arguments': {'file': 'bundles/memar/memar.md', 'heading': 'Abstract'}}},
                )
                payload = ''.join(json.dumps(message) + '\n' for message in messages)
                mcp = subprocess.run([str(executable), '--mcp'], cwd=other_folder, env=environment, input=payload.encode('utf-8'), capture_output=True, timeout=60)
                self.assertEqual(mcp.returncode, 0, mcp.stderr.decode('utf-8', errors='replace'))
                replies = [json.loads(line) for line in mcp.stdout.decode('utf-8').splitlines()]
                self.assertEqual([reply['id'] for reply in replies], [1, 2, 3])
                self.assertIn('task_ensure', {tool['name'] for tool in replies[1]['result']['tools']})
                self.assertFalse(replies[2]['result']['isError'])
                self.assertIn('## Abstract', replies[2]['result']['content'][0]['text'])
                self.assertEqual(exchange({'ping': True})['workers'], 0)
                child_ids = children(server.pid)
                self.assertEqual(child_ids, [], 'ordinary CLI and MCP requests execute in the resident process')
                if os.name == 'nt':
                    observed = subprocess.run(['powershell', '-NoProfile', '-Command', f'(Get-Process -Id {server.pid}).ProcessName'], capture_output=True, text=True, timeout=10)
                    self.assertEqual(observed.returncode, 0, observed.stderr)
                    self.assertEqual(observed.stdout.strip(), release.PROCESS_NAME)
                elif Path(f'/proc/{server.pid}/comm').is_file():
                    self.assertEqual(Path(f'/proc/{server.pid}/comm').read_text(encoding='utf-8').strip(), release.PROCESS_NAME)
            finally:
                exchange({'stop': True})
                server.wait(timeout=30)
            self.assertTrue(all(not alive(pid) for pid in child_ids), f'resident left child processes alive: {child_ids}')

if __name__ == '__main__':
    unittest.main()
