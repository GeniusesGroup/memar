#!/usr/bin/env python3
# For license and copyright information please see the LEGAL file in the code repository

"""Resolve the recorded source checkout and installed application location.

A user-level environment variable is written to the place the platform keeps it
— the registry-backed user environment on Windows, the user's shell profile on
POSIX — and that record is where the value lives. The process environment is
the copy a program started with, and a copy can be older than what it copied.

For each active location the persisted value decides, and the process copy only
fills in what the record does not say. MEMAR_REPO names the source checkout;
MEMAR_APP names the installed executable root.
"""
from __future__ import annotations
from collections.abc import Mapping
from importlib import import_module
_m_repository = import_module('bundles.memar.services.location.repository')
_m_fs_storage = import_module('bundles.memar_adaptor.fs.services.storage')
is_memar_repository = _m_repository.is_memar_repository
not_a_repository = _m_repository.not_a_repository
URI_Path = _m_fs_storage.URI_Path
Host_Path = _m_fs_storage.Host_Path
import os
import re
import sys
from pathlib import Path
from machine.console import fail, note
REPO_VARIABLE = 'MEMAR_REPO'
APP_VARIABLE = 'MEMAR_APP'
WINDOWS_ENVIRONMENT_KEY = 'Environment'
PROFILE_BEGIN = f'# >>> {REPO_VARIABLE} (written by Memar .agents/scripts/install.sh) >>>'
PROFILE_END = f'# <<< {REPO_VARIABLE} <<<'
INSTALL_HINT = f"run install.sh (POSIX) or install.ps1 (Windows) — the bootstrap in this folder, which a consuming project's AGENTS.md also names — or set {REPO_VARIABLE} yourself for this task"
NOTICE_REPORTED = False

def _storage_file(path: Path):
    return _m_fs_storage.Storage_File(path)

def shell_profile() -> Path:
    shell = Path(os.environ.get('SHELL', ''))
    name = shell.name
    if name == 'bash':
        return Path.home() / '.bashrc'
    if name == 'zsh':
        return Path.home() / '.zshrc'
    return Path.home() / '.profile'

def expand_recorded(value: str) -> str:
    """A recorded value with the variables Windows expands in it expanded.

    The value is written as REG_EXPAND_SZ, which Windows expands when it builds
    a new process's environment, so reading it back expands it too: the record
    and the copy of it agree by construction.
    """
    return os.path.expandvars(value).strip()

def profile_value(variable: str=REPO_VARIABLE) -> str:
    """What the user's shell profile records, or nothing."""
    try:
        text = _storage_file(shell_profile()).get_file_data().decode('utf-8')
    except OSError:
        return ''
    value = ''
    for line in text.splitlines():
        found = re.match(f'^\\s*(?:export\\s+)?{re.escape(variable)}\\s*=\\s*(.*?)\\s*$', line)
        if found:
            value = found.group(1)
    if len(value) >= 2 and value[0] == value[-1] and (value[0] in '"\''):
        value = value[1:-1]
    return value

def user_environment_value(variable: str=REPO_VARIABLE) -> str:
    """What the registry-backed user environment records, or nothing.

    The key is opened by name and the value read from it, which is the way the
    writing does it; asking a predefined key for a value whose name contains a
    backslash is not the same thing, and reports no value rather than a wrong one.
    """
    import winreg
    try:
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER, WINDOWS_ENVIRONMENT_KEY, 0, winreg.KEY_QUERY_VALUE) as key:
            value, kind = winreg.QueryValueEx(key, variable)
    except OSError:
        return ''
    text = str(value)
    return expand_recorded(text) if kind == winreg.REG_EXPAND_SZ else text.strip()

def persisted_value(variable: str=REPO_VARIABLE) -> str:
    """What the platform's own record of the variable holds, or nothing.

    This is the record: what a program started *now* would be given, whether or
    not this one was started before it was written.
    """
    if os.name == 'nt':
        return user_environment_value(variable)
    return profile_value(variable)

def write_profile_variable(value: str, variable: str=REPO_VARIABLE) -> Path:
    """Write the managed block, replacing it as a unit so re-running rewrites
    the value rather than appending a second export of the same name."""
    profile = shell_profile()
    begin = f'# >>> {variable} (written by Memar .agents/scripts/install.sh) >>>'
    end = f'# <<< {variable} <<<'
    line = f'export {variable}="{value}"'
    try:
        original = _storage_file(profile).get_file_data().decode('utf-8')
    except OSError:
        original = ''
    kept: list[str] = []
    inside = False
    for existing in original.splitlines():
        if existing == begin:
            inside = True
            continue
        if inside:
            if existing == end:
                inside = False
            continue
        kept.append(existing)
    while kept and (not kept[-1].strip()):
        kept.pop()
    block = [begin, line, end]
    _storage_file(profile).replace_bytes('\n'.join([*kept, '', *block, '']).encode('utf-8'))
    return profile

def write_user_variable(value: str, variable: str=REPO_VARIABLE) -> str:
    if os.name == 'nt':
        import winreg
        access = winreg.KEY_SET_VALUE | winreg.KEY_QUERY_VALUE
        with winreg.CreateKeyEx(winreg.HKEY_CURRENT_USER, WINDOWS_ENVIRONMENT_KEY, 0, access) as key:
            winreg.SetValueEx(key, variable, 0, winreg.REG_EXPAND_SZ, value)
        return "the current user's environment (HKCU\\Environment)"
    profile = write_profile_variable(value, variable)
    return str(profile)

def _remove_user_variable(variable: str) -> bool:
    if os.name == 'nt':
        import winreg
        try:
            with winreg.OpenKey(winreg.HKEY_CURRENT_USER, WINDOWS_ENVIRONMENT_KEY, 0, winreg.KEY_SET_VALUE) as key:
                winreg.DeleteValue(key, variable)
        except FileNotFoundError:
            return False
        except OSError as error:
            if getattr(error, 'winerror', None) == 2:
                return False
            raise
        return True
    profile = shell_profile()
    try:
        text = _storage_file(profile).get_file_data().decode('utf-8')
    except OSError:
        return False
    begin = f'# >>> {variable} (written by Memar .agents/scripts/install.sh) >>>'
    end = f'# <<< {variable} <<<'
    kept: list[str] = []
    inside = False
    removed = False
    for line in text.splitlines():
        if line == begin:
            inside = True
            removed = True
            continue
        if inside:
            if line == end:
                inside = False
            continue
        if re.match(r'^\s*(?:export\s+)?' + re.escape(variable) + r'\s*=', line):
            removed = True
            continue
        kept.append(line)
    if removed:
        _storage_file(profile).replace_bytes(('\n'.join(kept).rstrip() + '\n').encode('utf-8'))
    return removed

def remove_user_variable(variable: str) -> bool:
    if variable in {REPO_VARIABLE, APP_VARIABLE}:
        raise ValueError(f'{variable} is a repository or application location and cannot be removed through this operation')
    return _remove_user_variable(variable)

def report_stale_task(record: str, task: str) -> None:
    """Say that this task's copy disagrees with the record, and that the
    record is what was used. A stale copy is not a decision, and a reader who
    cannot see it cannot tell an install from a re-install."""
    global NOTICE_REPORTED
    if NOTICE_REPORTED:
        return
    NOTICE_REPORTED = True
    note(f"warning: {REPO_VARIABLE} in this task's environment disagrees with the record, so the record is used: recorded {record}, this task {task or 'unset'}")

def recorded_repo_value(environ: Mapping[str, str] | None=None) -> str:
    """What the variable says, or nothing. The only read of it in this folder.

    The record answers whenever it has an answer, including when this process
    started before it was written. It falls back to the process environment
    only where the record is silent: a value someone set for this run is a
    record for this run, and the folder README makes that equivalent to writing
    it. The two are never merged, and never averaged.
    """
    record = persisted_value(REPO_VARIABLE)
    task = (os.environ if environ is None else environ).get(REPO_VARIABLE, '').strip()
    if record and record != task:
        report_stale_task(record, task)
    return record or task

def recorded_repo() -> Host_Path | None:
    """The checkout the variable names, or None.

    None covers both ways it fails to be an answer: unset, and set to something
    that is not a Memar repository. Deciding which is which is the caller's, so
    it can say the right thing about each.
    """
    value = recorded_repo_value()
    if not value:
        return None
    path = Path(value).expanduser()
    if not path.is_absolute():
        return None
    return Host_Path(path) if is_memar_repository(path) else None

def resolve_memar_repo() -> Host_Path:
    """The checkout the variable names, or stop saying what to do about it.

    Never installs and never falls back to a location of its own: a task that
    quietly puts a repository on the machine produces a location nothing else
    agrees on, which is the failure the single variable exists to prevent.
    """
    value = recorded_repo_value()
    if not value:
        fail(f'{REPO_VARIABLE} is not set, so where the Memar source checkout lives on this machine is not recorded anywhere; {INSTALL_HINT}.')
    path = Path(value).expanduser()
    if not path.is_absolute():
        fail(f'{REPO_VARIABLE} must be an absolute path; got {value!r}. Nothing else is tried.')
    if not is_memar_repository(path):
        fail(f'{REPO_VARIABLE} points at {value}, and {not_a_repository(path)}. Nothing else is tried: {INSTALL_HINT}; to keep it, point {REPO_VARIABLE} at a Memar repository you already have.')
    return Host_Path(path.resolve())

def memar_app_value() -> str:
    record = persisted_value(APP_VARIABLE)
    task = os.environ.get(APP_VARIABLE, '').strip()
    if record and task and Path(record).resolve() != Path(task).resolve():
        note(f"warning: {APP_VARIABLE} in this task's environment disagrees with the record, so the record is used: recorded {record}, this task {task or 'unset'}")
    return record or task

def configured_application_root() -> Host_Path | None:
    """Return the configured host location for install-target selection, if usable."""
    value = memar_app_value()
    if not value:
        return None
    path = Path(value).expanduser()
    return None if is_memar_repository(path) else Host_Path(path)

def resolve_memar_app() -> Host_Path:
    value = memar_app_value()
    if not value:
        fail(f'{APP_VARIABLE} is not set; the installed executable root is not recorded. Run memar memar_install to register it.')
    path = Path(value).expanduser()
    if not path.is_absolute():
        fail(f'{APP_VARIABLE} must be an absolute path; got {value!r}. Nothing else is tried.')
    path = path.resolve()
    if not path.is_dir():
        fail(f'{APP_VARIABLE} points at {path}, which is not an installed application directory. Nothing else is tried; run memar memar_install to install the executable root.')
    return Host_Path(path)

def source_location(relative: URI_Path = URI_Path('')) -> Host_Path:
    """Resolve a repository-relative address at the machine/filesystem boundary."""
    source_root = resolve_memar_repo()
    return _m_fs_storage.host_path_at(source_root, relative)

def application_location(relative: URI_Path = URI_Path('')) -> Host_Path:
    """Resolve an application-relative address at the machine/filesystem boundary."""
    application_root = resolve_memar_app()
    return _m_fs_storage.host_path_at(application_root, relative)

def workspace_location(relative: URI_Path = URI_Path(''), working: Path | None=None, *, environ=None) -> Host_Path:
    """Resolve a workspace-relative address at the machine/filesystem boundary.

    A recorded source root is authoritative. When none is recorded, the request's
    working directory may identify the checkout that owns the workspace.
    """
    from importlib import import_module
    from bundles.memar.services.location.errors.errors import NoMemarRepository
    configured = recorded_repo_value() if environ is None else recorded_repo_value(environ)
    resolver = import_module('bundles.memar.services.location.services.resolve_memar_repo')
    try:
        root = resolver.resolve_memar_repo(
            bool(configured),
            Path(configured) if configured else None,
            Path(working if working is not None else Path.cwd()),
        )
    except NoMemarRepository as error:
        fail(str(error))
    return _m_fs_storage.host_path_at(Host_Path(root), relative)

def refuse_bogus_value() -> None:
    """A value that is set but names no Memar repository is reported, never
    quietly overwritten: something else put it there, and only the person who put
    it there can say what it was meant to be."""
    value = recorded_repo_value()
    if not value or recorded_repo() is not None:
        return
    fail(f"{REPO_VARIABLE} is set to {value}, and {not_a_repository(Path(value).expanduser())}. It was left as it is. Clear it and run this again — on POSIX `unset {REPO_VARIABLE}` in your shell profile, on Windows [Environment]::SetEnvironmentVariable('{REPO_VARIABLE}', $null, 'User') — or point it at a Memar repository.")
