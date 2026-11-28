#!/usr/bin/env python3
# For license and copyright information please see the LEGAL file in the code repository
from __future__ import annotations
import calendar
import ast
import contextlib
import json
import os
import shutil
import socket
import subprocess
import sys
import time
import tempfile
import zipfile
from importlib import import_module
from pathlib import Path
from typing import Callable
_m_errors = import_module('bundles.memar.services.update.errors.errors')
_m_bundle_modules = import_module('modules.computer.software.edges.manifest.services.bundle_modules')
FOLDER = ()
POINTER = 'current'
ARTIFACT_NAME = 'Memar.exe' if os.name == 'nt' else 'Memar'
EXECUTABLE = ARTIFACT_NAME
SERVER_EXECUTABLE = 'Memar'
ROLE_ARGUMENTS = {'cli': '--client', 'mcp': '--mcp', 'server': '--resident', 'migration-worker': '--migration-worker'}
MIGRATION_WORKER_MODULE = 'bundles.memar.services.update.widgets.release-migration.migration_worker'
MIGRATION_RUNTIME_MODULES = {
    'modules-plugable.management.task.widgets.migrate-content-labels.legacy_content_labels',
    'modules-plugable.management.task.widgets.migrate-content-labels.migrate_content_labels',
    MIGRATION_WORKER_MODULE,
}
SHIM_NAME = 'memar'
PROGRAM_NAME = 'Memar'
PROCESS_NAME = 'Memar'
ENTRY = 'memar_entry.py'
SERVER_ENTRY = 'server_entry.py'
BUNDLE = ('bundles', 'memar')
FACE = ('bundles', 'memar_adaptor', 'cli')
SHELVES = ((), BUNDLE, (*BUNDLE, 'services'), FACE)
FACE_DYNAMIC_IMPORTS = (
    'face_policy',
    'bundles.memar_adaptor.cli.call_names',
    'bundles.memar.services.location.memar_location',
    'bundles.memar.services.location.repository',
    'bundles.memar.services.location.errors.errors',
    'bundles.memar.services.location.services.resolve_memar_repo',
    'bundles.memar.services.update.services.release_current',
    'bundles.memar.services.update.release_types',
    'bundles.memar.targets.python.release',
    'bundles.memar.services.update.errors.errors',
    'bundles.memar_adaptor.fs.services.storage',
)
STAMP = '%Y%m%dT%H%M%SZ'
CMD_SHIM = 'memar.cmd'
CMD_TEXT = '@echo off\nsetlocal\nfor %%I in ("%~dp0.") do set "MEMAR_APP=%%~fI"\nset "MEMAR_REPO=@MEMAR_REPO@"\nset /p MEMAR_RELEASE=<"%~dp0current"\nset "EXE=%~dp0%MEMAR_RELEASE%\\Memar.exe"\nif not exist "%EXE%" (echo memar: release %MEMAR_RELEASE% is not installed 1>&2 & exit /b 1)\nif /I "%~1"=="resident_serve" (set "MEMAR_SERVER_EXE=%~dp0%MEMAR_RELEASE%\\Memar" & powershell.exe -NoProfile -WindowStyle Hidden -Command "$i=New-Object System.Diagnostics.ProcessStartInfo; $i.FileName=$env:MEMAR_SERVER_EXE; $i.Arguments=\'--resident\'; $i.UseShellExecute=$false; $i.CreateNoWindow=$true; [System.Diagnostics.Process]::Start($i).Id" & exit /b)\n"%EXE%" --client %*\nexit /b %ERRORLEVEL%\n'
SH_TEXT = (
    '#!/bin/sh\n'
    'here=$(dirname "$0")\n'
    'export MEMAR_APP=$(CDPATH= cd -- "$here" && pwd)\n'
    'export MEMAR_REPO=@MEMAR_REPO@\n'
    'read -r release < "$here/current"\n'
    "release=${release%$(printf '\\r')}\n"
    'if [ "${1-}" = "resident_serve" ]; then exec "$here/$release/Memar" --resident; fi\n'
    'if [ -f "$here/$release/Memar" ] && [ -x "$here/$release/Memar" ]; then exec "$here/$release/Memar" --client "$@"; fi\n'
    'echo "memar: release $release is not installed" >&2\n'
    'exit 1\n'
)
START_SECONDS = 120
BUILD_SECONDS = 540
RELEASES_TO_KEEP = 1

def releases_of(project: Path) -> Path:
    return Path(project).joinpath(*FOLDER)

def executable_of(project: Path) -> Path | None:
    try:
        name = current(project)
    except _m_errors.NoneInstalled:
        return None
    path = releases_of(project) / name / EXECUTABLE
    return path if path.is_file() else None

def server_executable_of(project: Path) -> Path | None:
    try:
        name = current(project)
    except _m_errors.NoneInstalled:
        return None
    path = releases_of(project) / name / SERVER_EXECUTABLE
    return path if path.is_file() else None

def program_of(project: Path) -> tuple[str, ...] | None:
    path = executable_of(project)
    return (str(path), ROLE_ARGUMENTS['cli']) if path is not None else None

def server_program_of(project: Path) -> tuple[str, ...] | None:
    path = server_executable_of(project)
    return (str(path), ROLE_ARGUMENTS['server']) if path is not None else None

def mcp_program_of(project: Path) -> tuple[str, ...] | None:
    path = server_executable_of(project)
    return (str(path), ROLE_ARGUMENTS['mcp']) if path is not None else None

def release_name() -> str:
    return time.strftime(STAMP, time.gmtime())

def point(project: Path, name: str) -> None:
    folder = releases_of(project)
    if not name or name in ('.', '..') or '/' in name or '\\' in name:
        raise _m_errors.ReleaseRefused(f'the release identifier {name!r} is not one folder name')
    if not (folder / name).is_dir():
        raise _m_errors.ReleaseRefused(f'the release {name!r} is not present under {folder}')
    folder.mkdir(parents=True, exist_ok=True)
    scratch = folder / f'{POINTER}.{os.getpid()}.tmp'
    scratch.write_text(name + '\n', encoding='utf-8')
    os.replace(scratch, folder / POINTER)

def _active_resident_release(project: Path) -> str | None:
    """The release held by the authenticated resident, if it is still answering."""
    try:
        state = json.loads((releases_of(project) / '.resident' / 'state.json').read_text(encoding='utf-8'))
        release = state.get('release')
        connection = socket.create_connection(('127.0.0.1', int(state['port'])), timeout=0.25)
        with connection:
            connection.sendall(json.dumps({'token': state['token'], 'ping': True}).encode('utf-8') + b'\n')
            answer = json.loads(connection.makefile('rb').readline())
        return str(release) if answer.get('pid') == state.get('pid') and release else None
    except (OSError, ValueError, KeyError, TypeError, AttributeError):
        return None

def prune_releases(project: Path, keep: int=RELEASES_TO_KEEP) -> tuple[str, ...]:
    """Keep the current release and any still serving requests; remove inactive legacy artifacts."""
    if keep < 1:
        raise ValueError('at least the current release must be kept')
    folder = releases_of(project)
    current_name = current(project)
    dated = []
    for candidate in folder.iterdir():
        if not candidate.is_dir():
            continue
        try:
            time.strptime(candidate.name, STAMP)
        except ValueError:
            continue
        dated.append(candidate)
    dated.sort(key=lambda candidate: candidate.name, reverse=True)
    retained = {current_name, *(candidate.name for candidate in dated[:keep])}
    active = _active_resident_releases(project)
    retained.update(active)
    removed = []
    refused = []
    for candidate in dated:
        if candidate.name in retained:
            continue
        try:
            shutil.rmtree(candidate)
        except OSError as denied:
            refused.append(f'{candidate.name} ({denied})')
            continue
        removed.append(candidate.name)
    legacy = Path(project) / 'releases'
    if legacy.is_dir():
        nested_active = _active_resident_releases(project).intersection(
            candidate.name for candidate in legacy.iterdir() if candidate.is_dir()
        )
        if not nested_active:
            try:
                shutil.rmtree(legacy)
                removed.append('releases')
            except OSError as denied:
                refused.append(f'releases ({denied})')
    legacy_temp = folder / 'temp'
    if legacy_temp.is_dir():
        try:
            shutil.rmtree(legacy_temp)
            removed.append('temp')
        except OSError as denied:
            refused.append(f'temp ({denied})')
    for failed in folder.glob('.failed-*'):
        if not failed.is_dir():
            continue
        try:
            shutil.rmtree(failed)
            removed.append(failed.name)
        except OSError as denied:
            refused.append(f'{failed.name} ({denied})')
    if refused:
        print('warning: release retention could not remove: ' + '; '.join(refused), file=sys.stderr)
    return tuple(removed)

def _active_resident_releases(project: Path) -> set[str]:
    """The release held by a live resident server."""
    try:
        state = json.loads((releases_of(project) / '.resident' / 'state.json').read_text(encoding='utf-8'))
        connection = socket.create_connection(('127.0.0.1', int(state['port'])), timeout=0.25)
        with connection:
            connection.sendall(json.dumps({'token': state['token'], 'ping': True}).encode('utf-8') + b'\n')
            answer = json.loads(connection.makefile('rb').readline())
        if answer.get('pid') != state.get('pid'):
            return set()
        return {str(state['release'])} if state.get('release') else set()
    except (OSError, ValueError, KeyError, TypeError, AttributeError):
        return set()

def current(project: Path) -> str:
    try:
        name = (releases_of(project) / POINTER).read_text(encoding='utf-8').strip()
    except OSError:
        raise _m_errors.NoneInstalled(f'no release is installed under {releases_of(project)}') from None
    if not name or name in ('.', '..') or '/' in name or '\\' in name or not (releases_of(project) / name).is_dir():
        raise _m_errors.NoneInstalled(f'the pointer names {name!r}, which is not a release under {releases_of(project)}')
    return name

def child_environment() -> dict[str, str]:
    environment = dict(os.environ)
    if getattr(sys, 'frozen', False):
        for key in [key for key in environment if key.startswith('_PYI_') or key == '_MEIPASS2']:
            del environment[key]
        original = environment.pop('LD_LIBRARY_PATH_ORIG', None)
        environment.pop('LD_LIBRARY_PATH', None)
        if original is not None:
            environment['LD_LIBRARY_PATH'] = original
    return environment

def builder() -> str:
    candidates = [shutil.which('python'), shutil.which('python3')] if getattr(sys, 'frozen', False) else [sys.executable]
    for python in candidates:
        if python and subprocess.run([python, '-c', 'import PyInstaller'], capture_output=True, env=child_environment()).returncode == 0:
            return python
    raise _m_errors.NoBuilder('no Python with the packaging tool (PyInstaller) is on the path')

def build(source: Path, releases: Path) -> Path:
    python = builder()
    source, releases = (Path(source).resolve(), Path(releases).resolve())
    name = release_name()
    for left in releases.glob('.build-*'):
        shutil.rmtree(left, ignore_errors=True)
    work = releases / f'.build-{name}'
    work.mkdir(parents=True)
    entry = source.joinpath(*BUNDLE, 'memar').read_text(encoding='utf-8')
    bootstrap = (
        "import sys\nfrom pathlib import Path\n"
        "if getattr(sys, 'frozen', False):\n"
        "    sys.path.append(str(Path(sys._MEIPASS) / 'memar-dynamic-sources.zip'))\n"
    )
    marker = 'from __future__ import annotations\n'
    if marker not in entry:
        raise _m_errors.BuildFailed(f'{source.joinpath(*BUNDLE, "memar")} has no future-import marker for the runtime bootstrap')
    entry = entry.replace(marker, marker + bootstrap, 1)
    (work / SERVER_ENTRY).write_text(entry, encoding='utf-8', newline='\n')
    names = _m_bundle_modules.modules_of(source.joinpath(*BUNDLE))
    hooks = work / 'hooks'
    hooks.mkdir()
    dynamic_hook = hooks / 'hook-bundles.memar_adaptor.cli.router.py'
    dynamic_hook.write_text(f'hiddenimports = {dynamic_imports(source)!r}\n', encoding='utf-8')
    def _pyinstaller() -> None:
        command = [python, '-m', 'PyInstaller', '--noconfirm', '--onedir', '--name', PROGRAM_NAME, '--distpath', str(work / 'dist'), '--workpath', str(work / 'work'), '--specpath', str(work / 'spec')]
        for shelf in SHELVES:
            command += ['--paths', str(source.joinpath(*shelf))]
        if os.name == 'nt':
            icon = source.joinpath(*BUNDLE, 'images', 'memar.ico')
            if not icon.is_file():
                raise _m_errors.BuildFailed(f'the Memar Windows icon is missing: {icon}')
            command += ['--icon', str(icon)]
        for each in FACE_DYNAMIC_IMPORTS:
            command += ['--hidden-import', each]
        for each in names:
            command += ['--hidden-import', each]
        # PyInstaller cannot consistently freeze namespace packages whose path
        # contains a hyphen. Keep those literal dynamic-import leaves in one
        # source archive; the entry adds that archive to the frozen import path.
        dynamic_archive = work / 'memar-dynamic-sources.zip'
        write_dynamic_source_archive(source, dynamic_archive)
        command += ['--add-data', f'{dynamic_archive}{os.pathsep}.']
        command += ['--additional-hooks-dir', str(hooks)]
        for each in (
            'bundles.memar_adaptor.cli.router',
            'bundles.memar_adaptor.cli.handler',
            'bundles.memar_adaptor.mcp.handler',
            'bundles.memar_adaptor.mcp.services._tools',
        'bundles.memar.services.resident.services.gateway',
            'bundles.memar.services.update.widgets.release-migration.release_migration',
        ):
            command += ['--hidden-import', each]
        command += ['--add-data', f'{source.joinpath(*BUNDLE, "manifest.yaml")}{os.pathsep}.']
        command += ['--add-data', f'{source.joinpath(*FACE, "memar")}{os.pathsep}bundles/memar_adaptor/cli']
        command.append(str(work / SERVER_ENTRY))
        log = work / 'build.log'
        try:
            with log.open('wb') as output:
                done = subprocess.run(command, stdout=output, stderr=subprocess.STDOUT, timeout=BUILD_SECONDS, env=child_environment())
        except subprocess.TimeoutExpired:
            shutil.rmtree(work, ignore_errors=True)
            raise _m_errors.BuildFailed(f'the Memar artifact build took longer than {BUILD_SECONDS} seconds and was stopped') from None
        if done.returncode != 0:
            kept = releases / f'build-failed-{name}.log'
            os.replace(log, kept)
            shutil.rmtree(work, ignore_errors=True)
            raise _m_errors.BuildFailed(f'the Memar artifact build ended with status {done.returncode}; its log is {kept}')
    _pyinstaller()
    # Keep a cmd.exe-launchable client image and an extensionless resident PE.
    # CreateProcess accepts the latter by full path, and Windows then exposes
    # its actual image name as Memar rather than only stripping .exe in APIs.
    if os.name == 'nt':
        packaged = work / 'dist' / PROGRAM_NAME / f'{PROGRAM_NAME}.exe'
        shutil.copy2(packaged, work / 'dist' / PROGRAM_NAME / SERVER_EXECUTABLE)
    made = releases / name
    os.replace(work / 'dist' / PROGRAM_NAME, made)
    shutil.rmtree(work, ignore_errors=True)
    try:
        starts(made, migration_worker=MIGRATION_WORKER_MODULE in names)
    except _m_errors.DoesNotStart:
        failed = releases / f'.failed-{made.name}'
        os.replace(made, failed)
        raise
    return made


def dynamic_imports(source: Path) -> tuple[str, ...]:
    """Literal import_module targets PyInstaller cannot discover statically.

    The CLI router is now executed in the resident server, so command
    services and their plugable collaborators must be present in the single
    release artifact too.
    """
    found: set[str] = set()
    roots = (Path(source) / 'modules', Path(source) / 'modules-plugable', Path(source) / 'bundles')
    for root in roots:
        if not root.is_dir():
            continue
        for file in root.rglob('*.py'):
            if any(part in {'tests', '__pycache__'} for part in file.parts):
                continue
            try:
                tree = ast.parse(file.read_text(encoding='utf-8'))
            except (OSError, SyntaxError, UnicodeError):
                continue
            for node in ast.walk(tree):
                if not isinstance(node, ast.Call) or not node.args:
                    continue
                function = node.func
                called = (isinstance(function, ast.Name) and function.id == 'import_module') or (
                    isinstance(function, ast.Attribute) and function.attr == 'import_module'
                )
                plugable = isinstance(function, ast.Name) and function.id == 'plugable_load'
                first = node.args[0]
                if (called or plugable) and isinstance(first, ast.Constant) and isinstance(first.value, str):
                    name = f'modules-plugable.{first.value}' if plugable else first.value
                    if name.startswith(('modules.', 'modules-plugable.', 'bundles.')):
                        found.add(name)
    # PyInstaller can collect a dynamic leaf module while omitting one of its
    # namespace-package parents (notably service folders whose names contain
    # hyphens). Include each real directory prefix as a hidden import too, so
    # import_module() can resolve the same dotted name in the frozen image.
    complete = set(found)
    for name in found:
        parts = name.split('.')
        for length in range(1, len(parts)):
            parent = '.'.join(parts[:length])
            if source.joinpath(*parts[:length]).is_dir():
                complete.add(parent)
    declared = set(_m_bundle_modules.modules_of(Path(source) / 'bundles' / 'memar'))
    return imports_for_release(complete, declared)

def dynamic_source_files(source: Path) -> tuple[tuple[Path, Path], ...]:
    """Plugin source tree required by runtime-composed import names.

    Plugin modules build import paths from catalog values and label names, so a
    literal-import scan cannot enumerate every target. Keep this small source
    tree beside the frozen code; the archive is about 1.8 MB in this checkout.
    """
    files: dict[Path, Path] = {}
    root = Path(source) / 'modules-plugable'
    for file in root.rglob('*.py'):
        if any(part in {'tests', '__pycache__'} for part in file.parts):
            continue
        files[file] = file.relative_to(source).parent
    return tuple(sorted(files.items(), key=lambda each: each[0].as_posix()))

def write_dynamic_source_archive(source: Path, archive: Path) -> Path:
    """Write one importable archive for the dynamic sources absent from PYZ."""
    source, archive = Path(source), Path(archive)
    files = dynamic_source_files(source)
    with zipfile.ZipFile(archive, 'w', compression=zipfile.ZIP_DEFLATED) as output:
        written: set[str] = set()
        for file, destination in files:
            for parent in (destination, *destination.parents):
                if parent == Path('.'):
                    continue
                package_file = source / parent / '__init__.py'
                archive_name = (parent / '__init__.py').as_posix()
                if archive_name not in written:
                    if package_file.is_file():
                        output.writestr(archive_name, package_file.read_bytes())
                    else:
                        output.writestr(archive_name, '')
                    written.add(archive_name)
            archive_name = (destination / file.name).as_posix()
            if archive_name not in written:
                output.writestr(archive_name, file.read_bytes())
                written.add(archive_name)
    return archive

def imports_for_release(imports, release_modules) -> tuple[str, ...]:
    """Drop every worker-only import from retired artifacts, keeping the state gate."""
    retained = set(imports)
    if MIGRATION_WORKER_MODULE not in set(release_modules):
        retained.difference_update(MIGRATION_RUNTIME_MODULES)
    return tuple(sorted(retained))

def verification_roles_for_release(migration_worker: bool) -> tuple[str, ...]:
    """Check the server and client roles, plus the maintenance worker when packaged."""
    return ('cli', 'mcp', 'server', 'migration-worker') if migration_worker else ('cli', 'mcp', 'server')

def starts(made: Path, *, migration_worker: bool=True) -> None:
    environment = child_environment()
    # Release verification must not schedule real project migrations.
    environment["MEMAR_RELEASE_MIGRATION_DISABLED"] = "1"
    program = Path(made) / ARTIFACT_NAME
    server_program = Path(made) / SERVER_EXECUTABLE
    roles = verification_roles_for_release(migration_worker)
    programs = tuple(([ROLE_ARGUMENTS[role], '--version'], None) for role in roles)
    if not program.is_file():
        raise _m_errors.DoesNotStart(f'{made} has no expected executable {ARTIFACT_NAME}')
    if not server_program.is_file():
        raise _m_errors.DoesNotStart(f'{made} has no resident executable {SERVER_EXECUTABLE}')
    for arguments, stdin in programs:
        try:
            done = subprocess.run([str(program), *arguments], input=stdin, capture_output=True, text=True, encoding='utf-8', errors='replace', env=environment, timeout=START_SECONDS)
        except subprocess.TimeoutExpired:
            raise _m_errors.DoesNotStart(f'{program} did not answer startup check {arguments!r} within {START_SECONDS} seconds') from None
        if done.returncode != 0 or ('--version' in arguments and 'Memar' not in done.stdout):
            raise _m_errors.DoesNotStart(f'{program} failed startup check {arguments!r}: status {done.returncode}; {done.stderr.strip()[-300:]}')

    # Verify the resident server and CLI/MCP calls before activation.
    with tempfile.TemporaryDirectory(prefix='memar-release-check-') as scratch:
        state_folder = Path(scratch) / 'resident'
        environment[import_module('machine.env_location').APP_VARIABLE] = str(Path(made).resolve().parent)
        with socket.socket() as reservation:
            reservation.bind(('127.0.0.1', 0))
            environment['MEMAR_MCP_PORT'] = str(reservation.getsockname()[1])
        environment['MEMAR_SERVER_STATE'] = str(state_folder)
        environment['MEMAR_DIAGNOSTICS'] = '1'
        try:
            server = subprocess.Popen([str(server_program), ROLE_ARGUMENTS['server']], stdin=subprocess.DEVNULL,
                                      stdout=subprocess.DEVNULL, stderr=subprocess.PIPE, env=environment)
        except OSError as failure:
            raise _m_errors.DoesNotStart(f'{program} could not start its resident: {failure}') from None
        state_path = state_folder / 'state.json'
        state = None
        try:
            until = time.monotonic() + START_SECONDS
            while time.monotonic() < until and server.poll() is None:
                try:
                    state = json.loads(state_path.read_text(encoding='utf-8'))
                    break
                except (OSError, ValueError):
                    time.sleep(0.05)
            if state is None:
                if server.poll() is None:
                    server.terminate()
                    server.wait(timeout=5)
                errors = server.stderr.read(1200).decode('utf-8', errors='replace') if server.stderr else ''
                raise _m_errors.DoesNotStart(f'{program} did not publish a resident locator: {errors[-500:]}')

            if os.name == 'nt':
                observed = subprocess.run(
                    ['powershell', '-NoProfile', '-Command',
                     f'$p = Get-CimInstance Win32_Process -Filter "ProcessId = {server.pid}"; '
                     '[pscustomobject]@{Name=$p.Name; ExecutablePath=$p.ExecutablePath} | ConvertTo-Json -Compress'],
                    capture_output=True, text=True, timeout=10,
                )
                try:
                    image = json.loads(observed.stdout)
                except (TypeError, ValueError):
                    image = None
                if (observed.returncode != 0 or not isinstance(image, dict)
                        or image.get('Name') != PROCESS_NAME
                        or Path(image.get('ExecutablePath', '')).name != SERVER_EXECUTABLE):
                    raise _m_errors.DoesNotStart(
                        f'{server_program} resident image name/path was not {PROCESS_NAME}/{SERVER_EXECUTABLE}: '
                        f'{observed.stdout.strip()} {observed.stderr.strip()}'
                    )
            elif Path(f'/proc/{server.pid}/comm').is_file():
                image_name = Path(f'/proc/{server.pid}/comm').read_text(encoding='utf-8').strip()
                if image_name != PROCESS_NAME:
                    raise _m_errors.DoesNotStart(
                        f'{server_program} resident image name was {image_name!r}, expected {PROCESS_NAME!r}'
                    )

            def exchange(request: dict) -> dict:
                phase = 'connect'
                first = None
                try:
                    connection = socket.create_connection(('127.0.0.1', int(state['port'])), timeout=START_SECONDS)
                    with connection:
                        connection.settimeout(START_SECONDS)
                        connection.sendall(json.dumps({'token': state['token'], **request}, ensure_ascii=False).encode('utf-8') + b'\n')
                        reader = connection.makefile('rb')
                        phase = 'first response'
                        first = json.loads(reader.readline())
                        if 'taken' in first:
                            phase = 'request answer'
                            return json.loads(reader.readline())
                        return first
                except (OSError, ValueError, KeyError) as failure:
                    detail = ''
                    if server.poll() is not None and server.stderr:
                        detail = server.stderr.read(1200).decode('utf-8', errors='replace')[-500:]
                    try:
                        detail += (state_folder / 'gateway.log').read_text(encoding='utf-8')[-500:]
                    except OSError:
                        pass
                    raise _m_errors.DoesNotStart(f'{program} resident request failed during {phase} (first={first!r}): {failure}; server status={server.poll()}; {detail}') from None

            cli = exchange({'kind': 'words', 'argv': ['content_get_section', 'bundles/memar/memar.md', 'Abstract'], 'cwd': str(Path.cwd()), 'env': environment, 'stdin': ''})
            if cli.get('status') != 0 or '## Abstract' not in cli.get('stdout', ''):
                raise _m_errors.DoesNotStart(f'{program} resident CLI check failed: {cli!r}')
            messages = (
                {'jsonrpc': '2.0', 'id': 1, 'method': 'initialize', 'params': {'protocolVersion': '2025-06-18', 'capabilities': {}, 'clientInfo': {'name': 'memar-release-check', 'version': '1'}}},
                {'jsonrpc': '2.0', 'id': 2, 'method': 'tools/list', 'params': {}},
                {'jsonrpc': '2.0', 'id': 3, 'method': 'tools/call', 'params': {'name': 'content_get_section', 'arguments': {'file': 'bundles/memar/memar.md', 'heading': 'Abstract'}}},
            )
            replies = []
            for message in messages:
                result = exchange({'kind': 'relay', 'relay': json.dumps(message, ensure_ascii=False), 'cwd': str(Path.cwd()), 'env': environment, 'stdin': ''})
                try:
                    replies.append(json.loads(result['line']))
                except (KeyError, TypeError, ValueError):
                    raise _m_errors.DoesNotStart(f'{program} returned malformed MCP relay output: {result!r}') from None
            tools = replies[1].get('result', {}).get('tools')
            if any('error' in reply for reply in replies) or not isinstance(tools, list) or not tools:
                raise _m_errors.DoesNotStart(f'{program} resident MCP tools/list check failed: {replies!r}')
            if replies[2].get('result', {}).get('isError'):
                raise _m_errors.DoesNotStart(f'{program} resident MCP call failed: {replies[2]!r}')
        finally:
            if server.poll() is None and state is not None:
                try:
                    exchange({'stop': True})
                except _m_errors.DoesNotStart:
                    server.terminate()
            try:
                server.wait(timeout=START_SECONDS)
            except subprocess.TimeoutExpired:
                server.terminate()
                server.wait(timeout=5)
            if server.stderr:
                server.stderr.close()


def module_file(source: Path, name: str) -> Path | None:
    source = Path(source)
    relative = Path(*name.split('.'))
    roots = (source / 'bundles' / 'memar' / 'services', source) if name.startswith('machine.') else (source,)
    for root in roots:
        base = root / relative
        for candidate in (base.with_name(base.name + '.py'), base / '__init__.py'):
            if candidate.is_file():
                return candidate
    return None

def built_at(folder: Path) -> float:
    try:
        return float(calendar.timegm(time.strptime(folder.name, STAMP)))
    except ValueError:
        return folder.stat().st_mtime

def _newer_source_file(source: Path, built: float) -> Path | None:
    source = Path(source)
    for entry in (source / 'bundles' / 'memar_adaptor' / 'cli' / 'memar', source.joinpath(*BUNDLE, 'memar')):
        if entry.is_file() and entry.stat().st_mtime > built:
            return entry
    for each in _m_bundle_modules.modules_of(source.joinpath(*BUNDLE)):
        file = module_file(source, each)
        if file is not None and file.stat().st_mtime > built:
            return file
    return None

def newer_source_file(source: Path, project: Path) -> Path | None:
    """The first source file newer than the current release, or None."""
    name = current(project)
    return _newer_source_file(source, built_at(releases_of(project) / name))

def stale_why(source: Path, project: Path) -> str:
    try:
        name = current(project)
    except _m_errors.NoneInstalled:
        return 'none installed'
    file = _newer_source_file(source, built_at(releases_of(project) / name))
    return f'{file.relative_to(source).as_posix()} is newer than release {name}' if file is not None else ''

def stale(source: Path, project: Path) -> bool:
    return bool(stale_why(source, project))

def write_shims(project: Path, repository: Path | None=None) -> None:
    folder = releases_of(Path(project))
    folder.mkdir(parents=True, exist_ok=True)
    repository_text = str(Path(repository).resolve()) if repository is not None else ''
    if os.name != 'nt':
        import shlex
        repository_text = shlex.quote(repository_text)
    for old in ('memar_server', 'memar_server.cmd', SHIM_NAME if os.name == 'nt' else CMD_SHIM):
        (folder / old).unlink(missing_ok=True)
    for name, text, newline, mode in (
        (CMD_SHIM, CMD_TEXT, CRLF, 0o644),
        (SHIM_NAME, SH_TEXT, LF, 0o755),
    ):
        if (name == CMD_SHIM) != (os.name == 'nt'):
            continue
        rendered = text.replace('@MEMAR_REPO@', repository_text)
        wanted = rendered.replace(LF, newline)
        try:
            if (folder / name).read_bytes() == wanted.encode('utf-8'):
                continue
        except OSError:
            pass
        scratch = folder / f'{name}.{os.getpid()}.tmp'
        with scratch.open('w', encoding='utf-8', newline=newline) as output:
            output.write(rendered)
        os.chmod(scratch, mode)
        os.replace(scratch, folder / name)

CRLF = chr(13) + chr(10)
LF = chr(10)
LOCK = '.apply'
LOCK_SECONDS = BUILD_SECONDS + START_SECONDS + 60

@contextlib.contextmanager
def locked(project: Path):
    folder = releases_of(project)
    folder.mkdir(parents=True, exist_ok=True)
    path = folder / LOCK
    try:
        if time.time() - path.stat().st_mtime > LOCK_SECONDS:
            path.unlink()
    except OSError:
        pass
    try:
        descriptor = os.open(path, os.O_CREAT | os.O_EXCL | os.O_WRONLY)
    except FileExistsError:
        raise _m_errors.ReleaseRefused(f'another update is building a release ({path})') from None
    try:
        os.write(descriptor, str(os.getpid()).encode('utf-8'))
        os.close(descriptor)
        yield
    finally:
        with contextlib.suppress(OSError):
            path.unlink()

def install(source: Path, project: Path, build: Callable[[Path, Path], Path]=build, starts: Callable[[Path], None] | None=None) -> str:
    folder = releases_of(project)
    with locked(project):
        made = build(source, folder)
        if starts is not None:
            try:
                starts(made)
            except _m_errors.DoesNotStart:
                failed = folder / f'.failed-{made.name}'
                if made.exists():
                    os.replace(made, failed)
                raise
        try:
            write_shims(project)
            point(project, made.name)
        except OSError as error:
            raise _m_errors.ReleaseRefused(f'the release {made.name} was built and could not be made current: {error}') from None
    return made.name
