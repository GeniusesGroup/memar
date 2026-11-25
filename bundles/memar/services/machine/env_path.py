#!/usr/bin/env python3
# For license and copyright information please see the LEGAL file in the code repository

"""The user's PATH, read from the record and written to deliberately.

Split out of the installer because the concern is not Memar's: what a
machine's PATH says, and how a program asks to be added to it, is the same
question for anything installed on that machine, and the day a second thing
wants to be on it is the day the answer must not be written again.
`bundles/memar/services/install/services/machine.py` is the one place that decides *about Memar*;
this is the one place that decides *about the machine's environment*, and the
installer asks it the same way it asks `bundles/memar/services/location/repository.py`
whether a folder qualifies.

Two facts about PATH drive everything here. It is **per-process**: a shell
opened before a change does not see it, which is why the installer says so
rather than letting a person discover it. And it is **written down separately
from the copy a process inherited**, so a re-run that reads only its own copy
would add the same entry again on every run — the check below reads both, and
the written one is what decides.
"""
from __future__ import annotations
import os
import re
import sys
from importlib import import_module
from pathlib import Path
_m_fs_storage = import_module('bundles.memar_adaptor.fs.services.storage')
WINDOWS_ENVIRONMENT_KEY = 'Environment'
_PROFILE_PATH_ASSIGNMENT = re.compile(r'^(\s*(?:export\s+)?PATH\s*=\s*)(.*?)(\r?\n)?$')

def _storage_file(path: Path):
    return _m_fs_storage.Storage_File(path)

def persisted_user_path() -> str:
    """The user's PATH as it is written down, not as this process inherited it.

    The written one is what makes a second installer run a no-op. A shell that
    opened before the install holds a copy without the entry and would otherwise
    report the directory missing every time.
    """
    if sys.platform == 'win32':
        try:
            import winreg
            with winreg.OpenKey(winreg.HKEY_CURRENT_USER, WINDOWS_ENVIRONMENT_KEY, 0, winreg.KEY_QUERY_VALUE) as key:
                value, _ = winreg.QueryValueEx(key, 'PATH')
                return str(value)
        except OSError:
            return ''
    for name in ('.profile', '.bashrc', '.zshrc'):
        try:
            text = _storage_file(Path.home() / name).get_file_data().decode('utf-8', errors='replace')
        except OSError:
            continue
        for line in text.splitlines():
            if line.startswith('export PATH='):
                return line[len('export PATH='):].strip().strip('"').strip("'")
    return ''

def holds(directory: Path) -> bool:
    """Whether a directory is already reachable by a bare name.

    Both sources are consulted and either one answers, because a directory can be
    in the written PATH and absent from this process's copy, or the reverse.
    Windows compares case-insensitively, where two spellings of one directory are
    one directory and a duplicate entry is noise a person notices and asks about.
    """
    target = directory.resolve()
    for source in (persisted_user_path(), os.environ.get('PATH', '')):
        for part in source.split(os.pathsep):
            cleaned = part.strip().strip('"')
            if not cleaned:
                continue
            try:
                if Path(cleaned).resolve() == target:
                    return True
            except OSError:
                continue
    return False

def _broadcast_environment_change() -> None:
    """Tell already-running programs that the user environment changed.

    Writing the registry key is only half of it. Explorer holds a cached copy of
    the user environment and hands that copy to every process it starts, so a
    value written without a broadcast is invisible to every terminal, editor, and
    tool launched from the desktop — forever, until Explorer itself restarts. The
    broadcast is what `setx` does and what a direct `SetValueEx` does not, which
    is why a registry write here is correct for what `setx` truncates and still
    has to make up for what `setx` would have done.

    Best effort by design: a shell that misses the broadcast still reads the new
    value when it is started with a fresh environment, so failing to broadcast is
    a delay, not a wrong answer, and must not fail the install.
    """
    if sys.platform != 'win32':
        return
    try:
        import ctypes
        HWND_BROADCAST = 65535
        WM_SETTINGCHANGE = 26
        SMTO_ABORTIFHUNG = 2
        result = ctypes.windll.user32.SendMessageTimeoutW(HWND_BROADCAST, WM_SETTINGCHANGE, 0, ctypes.c_wchar_p('Environment'), SMTO_ABORTIFHUNG, 5000, None)
        del result
    except Exception:
        return

def prepend(directory: Path) -> str:
    """Add a directory at the front of the user's PATH; return what was written.

    Front, not end, because the thing being added is the framework a person is
    about to use and an older copy of the same name earlier in the PATH would be
    found first — a wrong answer that looks like a right one.
    """
    if sys.platform == 'win32':
        import winreg
        access = winreg.KEY_SET_VALUE | winreg.KEY_QUERY_VALUE
        with winreg.CreateKeyEx(winreg.HKEY_CURRENT_USER, WINDOWS_ENVIRONMENT_KEY, 0, access) as key:
            existing, _ = winreg.QueryValueEx(key, 'PATH')
            updated = f'{directory}{os.pathsep}{existing}' if existing else str(directory)
            winreg.SetValueEx(key, 'PATH', 0, winreg.REG_EXPAND_SZ, updated)
        _broadcast_environment_change()
        return 'the user environment (HKCU\\Environment\\PATH)'
    shell_file = '.zshrc' if _storage_file(Path.home() / '.zshrc').exists() else '.profile'
    _storage_file(Path.home() / shell_file).append_bytes(f'export PATH="{directory}:$PATH"\n'.encode('utf-8'))
    return f'~/{shell_file}'

def ensure_on_path(directory: Path, exists: callable) -> list[str]:
    """Put a directory on the user's PATH if it holds what the caller expects.

    `exists` is asked about one named file inside the directory, so a directory
    that does not hold the thing being installed is left alone rather than
    advertised. Returns what to report; every step is idempotent.
    """
    if not exists(directory):
        return [f'{directory} holds nothing to install; PATH left alone']
    if holds(directory):
        return [f'{directory} is already on PATH']
    try:
        where = prepend(directory)
    except OSError as error:
        return [f'could not add {directory} to PATH ({error}); add it yourself: export PATH="{directory}:$PATH"']
    return [f'added {directory} to {where}', 'a new shell sees it; open ones do not']

def _parts(source: str) -> list[str]:
    return [part.strip().strip('"') for part in source.split(os.pathsep) if part.strip().strip('"')]

def _same(left: Path, right: Path) -> bool:
    try:
        return left.resolve() == right.resolve()
    except OSError:
        return False

def _remove_profile_path_entry(line: str, target: Path) -> tuple[str, bool]:
    """Remove TARGET only from a simple PATH assignment that names it exactly."""
    match = _PROFILE_PATH_ASSIGNMENT.match(line)
    if match is None:
        return line, False
    raw_value = match.group(2).strip()
    quote = raw_value[0] if len(raw_value) >= 2 and raw_value[0] == raw_value[-1] and raw_value[0] in {'"', "'"} else ''
    value = raw_value[1:-1] if quote else raw_value
    parts = value.split(os.pathsep)
    kept: list[str] = []
    removed = False
    for part in parts:
        if part in {'$PATH', '${PATH}'}:
            kept.append(part)
            continue
        if part:
            try:
                if _same(Path(part), target):
                    removed = True
                    continue
            except OSError:
                pass
        kept.append(part)
    if not removed:
        return line, False
    updated_value = os.pathsep.join(kept)
    if updated_value in {'$PATH', '${PATH}'}:
        return '', True
    updated_raw = f'{quote}{updated_value}{quote}' if quote else updated_value
    return f'{match.group(1)}{updated_raw}{match.group(3) or ""}', True

def remove_from_path(directory: Path) -> list[str]:
    """Drop DIRECTORY from the persisted user PATH when present; leave the process copy alone.

    Idempotent: a directory that is not on the written PATH reports that and writes nothing.
    """
    target = Path(directory)
    if sys.platform == 'win32':
        import winreg
        access = winreg.KEY_SET_VALUE | winreg.KEY_QUERY_VALUE
        try:
            with winreg.CreateKeyEx(winreg.HKEY_CURRENT_USER, WINDOWS_ENVIRONMENT_KEY, 0, access) as key:
                existing, _ = winreg.QueryValueEx(key, 'PATH')
                kept = [part for part in _parts(str(existing)) if not _same(Path(part), target)]
                if len(kept) == len(_parts(str(existing))):
                    return [f'{directory} was not on PATH']
                winreg.SetValueEx(key, 'PATH', 0, winreg.REG_EXPAND_SZ, os.pathsep.join(kept))
            _broadcast_environment_change()
            return [f'removed {directory} from the user environment (HKCU\\Environment\\PATH)', 'a new shell sees it; open ones do not']
        except OSError as error:
            return [f'could not remove {directory} from PATH ({error})']
    shell_file = '.zshrc' if _storage_file(Path.home() / '.zshrc').exists() else '.profile'
    path = Path.home() / shell_file
    try:
        text = _storage_file(path).get_file_data().decode('utf-8', errors='replace')
    except OSError as error:
        return [f'could not read {path} ({error})']
    lines: list[str] = []
    removed = False
    for line in text.splitlines(keepends=True):
        remaining, found = _remove_profile_path_entry(line, target)
        lines.append(remaining)
        removed = removed or found
    if not removed:
        return [f'{directory} was not on PATH']
    try:
        _storage_file(path).replace_bytes(''.join(lines).encode('utf-8'))
    except OSError as error:
        return [f'could not rewrite {path} ({error})']
    return [f'removed {directory} from ~/{shell_file}', 'a new shell sees it; open ones do not']
