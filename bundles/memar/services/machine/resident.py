#!/usr/bin/env python3
# For license and copyright information please see the LEGAL file in the code repository

"""machine/resident.py — the `memar` program's side of the server: ask it, start it, hand a call to it.

**Why it is here.** The server holds Memar loaded once; a call of the command is a small process that sends its
words to it and prints what comes back, so the whole cost of a call is this interpreter's start and a local round
trip. This file imports nothing of Memar's that is heavy, because the program that uses it is built without the
rest.

Every call uses the resident; `MEMAR_SERVER=0` is refused so source and installed use cannot silently
diverge. The resident stays available between calls by default.

- A server that is not running is started under a cross-process startup lock and the call waits
  for it, up to `START_WAIT_SECONDS`.
- A call the server does not take up within `TAKEN_SECONDS` (it is busy with another, or stuck) is not run by it:
  the server, finding the connection closed when it gets to it, does not run it.
- Once a call is taken up it is not run again: a verb may have changed files, and running it twice is worse than
  saying that the answer was lost.

**What is sent**: the words as typed, this process's folder and environment, what it was given on standard input,
and a token from the state file. **What comes back**: the verb's stdout and stderr, whole, and its status, which
are written as the command would have written them. Installed releases share one locator under
`MEMAR_APP/.resident/state.json`; a source run uses `MEMAR_REPO/temp/resident/state.json`.
The locator remains after shutdown and is authenticated against a live local socket before a client uses it.
"""
from __future__ import annotations
import importlib
import json
import os
import subprocess
import sys
import time
from pathlib import Path
from bundles.memar_adaptor.fs.services.storage import Host_Path, URI_Path, host_path_at
ENABLE = 'MEMAR_SERVER'
OFF = '0'
FOLDER = ('temp', 'resident')
STATE = 'state.json'
STARTING = 'starting'
START_WAIT_SECONDS = 60
CONNECT_SECONDS = 0.5
TAKEN_SECONDS = 5.0
MOST_BYTES = 64 * 1024 * 1024
CREATION_FLAGS = 512 | 134217728

def folder(top: Host_Path) -> Host_Path:
    state = os.environ.get('MEMAR_SERVER_STATE', '').strip()
    if state:
        return Host_Path(Path(state).expanduser().resolve())
    application = _application_top(top)
    if application != top or getattr(sys, 'frozen', False) or host_path_at(top, URI_Path('current')).is_file():
        return host_path_at(application, URI_Path('.resident'))
    return host_path_at(top, URI_Path('/'.join(FOLDER)))

def _application_top(top: Host_Path) -> Host_Path:
    source = top
    if not getattr(sys, 'frozen', False) and host_path_at(source, URI_Path('bundles/memar/manifest.yaml')).is_file():
        return source
    if getattr(sys, 'frozen', False):
        candidate = Host_Path(Path(sys.executable).resolve().parents[1])
        locations = importlib.import_module('machine.env_location')
        configured = os.environ.get(locations.APP_VARIABLE, '').strip()
        if configured and Host_Path(Path(configured).expanduser().resolve()) != candidate:
            raise RuntimeError(f'installed Memar executable is outside {locations.APP_VARIABLE} releases: {sys.executable}')
        return candidate
    try:
        locations = importlib.import_module('machine.env_location')
        candidate = locations.application_location(locations.URI_Path(''))
        if candidate.is_dir():
            return candidate
    except (Exception, SystemExit):
        pass
    return top

def read_line(connection) -> bytes:
    """One line from CONNECTION, without its end; b"" when the other side closed before sending one."""
    chunks, size = ([], 0)
    while True:
        chunk = connection.recv(65536)
        if not chunk:
            break
        chunks.append(chunk)
        size += len(chunk)
        if chunk.endswith(b'\n') or size > MOST_BYTES:
            break
    return b''.join(chunks).rstrip(b'\r\n')

def state_of(top: Host_Path) -> dict | None:
    try:
        state = json.loads(host_path_at(folder(top), URI_Path(STATE)).read_text(encoding='utf-8'))
    except (OSError, ValueError):
        return None
    return state if isinstance(state, dict) and {'port', 'token'} <= state.keys() else None

def current_release(top: Host_Path) -> str | None:
    if not getattr(sys, 'frozen', False) and host_path_at(top, URI_Path('bundles/memar/manifest.yaml')).is_file():
        return None
    if getattr(sys, 'frozen', False) or _application_top(top) != top:
        try:
            top = _application_top(top)
            identifier = host_path_at(top, URI_Path('current')).read_text(encoding='utf-8').strip()
            if not identifier or identifier in ('.', '..') or '/' in identifier or '\\' in identifier:
                return None
            return identifier if host_path_at(top, URI_Path(identifier)).is_dir() else None
        except (OSError, ValueError):
            return None
    try:
        return str(importlib.import_module('bundles.memar.services.update.services.release_current').current(top))
    except Exception:
        return None

def ask(top: Host_Path, request: dict, timeout: float | None=None, stdin=None, *, endpoint: dict | None=None, check_release: bool=True) -> dict | None:
    """The resident process's answer to REQUEST; None when nothing was handed over (no state, no connection, a refusal)."""
    import socket
    state = endpoint if isinstance(endpoint, dict) else state_of(top)
    if state is None:
        return None
    if check_release and state.get('release') is not None:
        current = current_release(top)
        if current is not None and str(state['release']) != current:
            try:
                connection = socket.create_connection(('127.0.0.1', int(state['port'])), timeout=CONNECT_SECONDS)
                with connection:
                    connection.sendall(json.dumps({'token': state['token'], 'stop': True}).encode('utf-8') + b'\n')
            except (OSError, ValueError):
                pass
            return None
    try:
        connection = socket.create_connection(('127.0.0.1', int(state['port'])), timeout=CONNECT_SECONDS)
    except (OSError, ValueError):
        return None
    with connection:
        connection.settimeout(TAKEN_SECONDS)
        try:
            connection.sendall(json.dumps({'token': state['token'], **request}, ensure_ascii=False).encode('utf-8') + b'\n')
            reader = connection.makefile('rb')
            first = reader.readline()
        except OSError:
            return None
        answer = _decoded(first)
        if answer is None or 'refused' in answer:
            return None
        if 'taken' in answer:
            connection.settimeout(timeout)
            try:
                answer = _decoded(reader.readline())
                while answer is not None and answer.get('need') == 'stdin':
                    text = stdin() if callable(stdin) else ''
                    connection.sendall(json.dumps({'stdin': text}, ensure_ascii=False).encode('utf-8') + bytes([10]))
                    answer = _decoded(reader.readline())
            except OSError:
                return {'lost': True}
    return answer if answer is not None else {'lost': True}

def _decoded(line: bytes) -> dict | None:
    try:
        answer = json.loads(line)
    except ValueError:
        return None
    return answer if isinstance(answer, dict) else None

def server_command(top: Host_Path) -> tuple[str, ...] | None:
    """The resident role of the artifact currently selected under MEMAR_APP."""
    source = top
    if not getattr(sys, 'frozen', False):
        entry = host_path_at(source, URI_Path('bundles/memar/memar'))
        if host_path_at(source, URI_Path('bundles/memar/manifest.yaml')).is_file() and entry.is_file():
            return (sys.executable, str(entry), '--resident')
    top = _application_top(source)
    identifier = current_release(top)
    # The extensionless PE artifact makes the actual Windows image name match
    # the visible process identity instead of relying on APIs that strip .exe.
    name = 'Memar'
    installed_path = host_path_at(top, URI_Path(f'{identifier}/{name}')) if identifier else None
    installed = (str(installed_path), '--resident') if installed_path is not None and installed_path.is_file() else None
    if installed is not None:
        return installed
    if getattr(sys, 'frozen', False):
        return None
    entry = host_path_at(top, URI_Path('bundles/memar/memar'))
    return (sys.executable, str(entry), '--resident') if entry.is_file() else None

def start(top: Host_Path) -> bool:
    """Start the current server once and keep the startup lock until it answers or exits."""
    command = server_command(top)
    if command is None:
        return False
    marker = host_path_at(folder(top), URI_Path(STARTING))
    try:
        marker.parent.mkdir(parents=True, exist_ok=True)
        with marker.open('a+b') as lock:
            if os.name == 'nt':
                import msvcrt
                try:
                    lock.seek(0)
                    msvcrt.locking(lock.fileno(), msvcrt.LK_NBLCK, 1)
                except OSError:
                    return True
            else:
                import fcntl
                try:
                    fcntl.flock(lock.fileno(), fcntl.LOCK_EX | fcntl.LOCK_NB)
                except OSError:
                    return True
            if ask(top, {'ping': True}) is not None:
                return True
            lock.seek(0)
            lock.truncate()
            lock.write(str(os.getpid()).encode('ascii'))
            lock.flush()
            options = {'creationflags': CREATION_FLAGS} if os.name == 'nt' else {'start_new_session': True}
            process = subprocess.Popen(list(command), stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, close_fds=True, **options)
            deadline = time.monotonic() + START_WAIT_SECONDS
            while time.monotonic() < deadline:
                if ask(top, {'ping': True}) is not None:
                    return True
                if process.poll() is not None:
                    return False
                time.sleep(0.1)
            return False
    except OSError:
        return False

def await_server(top: Host_Path) -> bool:
    """Whether the server answers within START_WAIT_SECONDS, started if it was not running."""
    return await_gateway(top)

def await_gateway(top: Host_Path) -> bool:
    """Upgrade an older resident in place, then require the stable HTTP gateway."""
    state = state_of(top)
    if state is not None:
        live = ask(top, {'ping': True})
        wanted_release = current_release(top)
        if live is not None and state.get('gateway') and (
            wanted_release is None or state.get('release') == wanted_release
        ):
            return True
        if live is not None:
            ask(top, {'stop': True}, endpoint=state, check_release=False)
            until = time.monotonic() + START_WAIT_SECONDS
            while time.monotonic() < until:
                if ask(top, {'ping': True}, endpoint=state, check_release=False) is None:
                    break
                time.sleep(0.1)
    if not start(top):
        return False
    end = time.monotonic() + START_WAIT_SECONDS
    while time.monotonic() < end:
        current = state_of(top)
        if current is not None and current.get('gateway') and ask(top, {'ping': True}, endpoint=current, check_release=False) is not None:
            return True
        time.sleep(0.1)
    return False

def served_call(call: dict, top: Host_Path, stdin=None) -> int | None:
    """The status of CALL when the server answered it, its output written here; None when no server took it up."""
    answer = ask(top, call, stdin=stdin)
    if answer is None:
        return None
    if 'stdout' not in answer:
        sys.stderr.write('memar: the server stopped before it answered' + (': ' + str(answer['failed']) if 'failed' in answer else '; the call may or may not have run') + '.' + chr(10))
        return 1
    for stream, text in ((sys.stdout, answer['stdout']), (sys.stderr, answer.get('stderr', ''))):
        if text:
            stream.flush()
            stream.buffer.write(text.encode('utf-8'))
            stream.buffer.flush()
    return int(answer.get('status', 0))
