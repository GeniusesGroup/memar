#!/usr/bin/env python3
# For license and copyright information please see the LEGAL file in the code repository

"""resident/services/serve.py — `memar resident_serve`: the server, which answers requests over a local socket.

**What it is.** A request has a kind. The server finds the handler of that kind among the modules the release
declares as `<bundle>.<part>.handler`, gives it the request and sends back what it answers; a request of the kind
`run` is the face-neutral one (fields and the names of the runs), answered by `dispatch.py`. The server knows no
kind by name: what a kind means, a command line or a relayed message or any other way of asking, is the handler's,
and a new way of asking is a new handler, not a change here. The command's side, `machine/resident.py`, says
how a client finds the server and starts it.

**One resident server per installed application.** The resident writes a stable local locator (port, token, process
id) once it listens and owns the CLI request socket, MCP HTTP listener, imported service modules and their caches.
Requests execute in this same process; there is no backend process behind the resident.
Installed releases share `MEMAR_APP/.resident/state.json`; a source run uses
`MEMAR_REPO/temp/resident/state.json` when no installed `MEMAR_APP/current` exists. The locator remains after shutdown and is overwritten at the next start;
a client must connect and authenticate, so a stale locator does not mean the process is live. A request without
the token is refused and nothing runs.

**Every admitted connection has a thread** to read its request, up to the gateway's 64-connection limit for each face.
Handlers execute in the resident, so imported service modules and caches are shared. Each request carries cwd,
environment, stdin, identity, and session explicitly. Dispatch does not alter process-wide cwd, environment or
standard streams. The resident stays warm by default
(`MEMAR_SERVER_IDLE=-1`); `0` exits after active work drains. Stop closes admission and drains accepted work.
"""
from __future__ import annotations
import argparse
import hmac
import json
import os
import secrets
import socket
import sys
import threading
import time
from pathlib import Path
from bundles.memar_adaptor.fs.services.storage import Host_Path, URI_Path, host_path_at
from machine.resident import STATE, ask, folder, read_line, state_of
from importlib import import_module
_m_memar_location = import_module('bundles.memar.services.location.memar_location')
COMMAND = 'serve'
IDLE_SECONDS = -1
IDLE_ENV = 'MEMAR_SERVER_IDLE'
TICK_SECONDS = 0.25
RUN_KIND = 'run'
SLOW_LOG = 'slow.log'
SLOW_SECONDS = 5.0
REQUEST_SECONDS = 30
FINISH_SECONDS = 10

def describe(verbs):
    verbs.add_parser(COMMAND, help='run the resident process in this terminal until stopped', description="Run the resident process: listen on 127.0.0.1 and answer the `memar` command's calls.\nMEMAR_SERVER_IDLE is seconds: -1 keeps the resident warm (default), 0 exits after active work drains,\nand a positive number sets its idle lifetime. The resident drains accepted calls before stopping.", formatter_class=argparse.RawDescriptionHelpFormatter)
    return run

def release_of(top: Host_Path) -> str | None:
    if getattr(sys, 'frozen', False):
        return Path(sys.executable).resolve().parent.name
    try:
        return str(import_module('bundles.memar.services.update.services.release_current').current(top))
    except Exception:
        return None

def write_state(top: Host_Path, port: int, token: str, release: str | None) -> Host_Path:
    path = host_path_at(folder(top), URI_Path(STATE))
    path.parent.mkdir(parents=True, exist_ok=True)
    scratch = path.with_suffix(f'.{os.getpid()}.tmp')
    scratch.write_text(json.dumps({'pid': os.getpid(), 'port': port, 'token': token, 'release': release,
                                   'gateway': True, 'started': time.time()}), encoding='utf-8')
    os.replace(scratch, path)
    return path

def gone(connection) -> bool:
    """Whether the other side has closed CONNECTION, as a call that gave up waiting has: nothing more to read, end of stream."""
    import select
    readable, _, _ = select.select([connection], [], [], 0)
    if not readable:
        return False
    try:
        return connection.recv(1, socket.MSG_PEEK) == b''
    except OSError:
        return True

def ours(top: Host_Path, token: str) -> bool:
    state = state_of(top)
    return state is not None and state.get('token') == token

def sent(connection, message: dict) -> None:
    connection.sendall(json.dumps(message, ensure_ascii=False).encode('utf-8') + b'\n')


class Resident:

    def __init__(self, top: Host_Path | None=None, token: str | None=None) -> None:
        if top is not None:
            self.top = top
        elif getattr(sys, 'frozen', False):
            self.top = Host_Path(Path(sys.executable).resolve().parents[1])
        else:
            self.top = _m_memar_location.workspace_location(_m_memar_location.URI_Path(''))
        self.token = token or secrets.token_hex(16)
        self.stopping = False
        self.answered = 0
        self.active = 0
        self.last = time.monotonic()
        self.cwd = os.getcwd()
        self.env = dict(os.environ)
        self.release = release_of(self.top)
        self.guard = threading.Lock()
        self.handlers_lock = threading.Lock()
        self.handlers = None

    def handler_of(self, call: dict):
        """The module that answers the kind of CALL: None for the face-neutral kind, a refusal for a kind nobody handles."""
        kind = call.get('kind', RUN_KIND)
        if kind in (RUN_KIND, 'words'):
            return None
        if self.handlers is None:
            with self.handlers_lock:
                if self.handlers is None:
                    names = import_module('modules.knowledge.label.primitive.declared_label').DeclaredLabel.declared_modules()
                    handlers = {}
                    for name in names:
                        if name.startswith('bundles.') and name.endswith('.handler'):
                            module = import_module(name)
                            handlers[module.KIND] = module
                    self.handlers = handlers
        if kind not in self.handlers:
            raise KeyError(kind)
        return self.handlers[kind]

    def run(self, call: dict, fetch_stdin) -> dict:
        """Run an accepted request in this resident, with explicit request context."""
        with self.guard:
            self.answered += 1
        try:
            handler = self.handler_of(call)
        except KeyError as kind:
            return {'failed': f'no handler answers a request of kind {kind}'}
        request = dict(call)
        request.setdefault('cwd', self.cwd)
        request.setdefault('env', dict(self.env))
        if request.get('stdin_lazy'):
            request['stdin'] = fetch_stdin
        else:
            request.setdefault('stdin', '')
        try:
            if request.get('kind') == 'words':
                return import_module('bundles.memar_adaptor.cli.handler').answer(request)
            if handler is None:
                return import_module('bundles.memar.services.dispatch.dispatch').handle(request)
            return handler.answer(request)
        except Exception as failure:
            return {'failed': f'{type(failure).__name__}: {failure}'}

    def handle(self, connection) -> None:
        """One connection: a request line, then its answer from the resident."""
        with self.guard:
            self.active += 1
        try:
            with connection:
                connection.settimeout(REQUEST_SECONDS)
                try:
                    self.converse(connection)
                except OSError:
                    pass
        finally:
            with self.guard:
                self.active -= 1
                self.last = time.monotonic()

    def converse(self, connection) -> None:
        line = read_line(connection)
        try:
            call = json.loads(line)
        except ValueError:
            call = None
        if not isinstance(call, dict) or not hmac.compare_digest(str(call.get('token', '')), self.token):
            sent(connection, {'refused': 'not allowed'})
            return
        if call.get('ping'):
            sent(connection, {'pid': os.getpid(), 'calls': self.answered, 'workers': 0})
            return
        if call.get('stop'):
            self.stopping = True
            sent(connection, {'stopped': True})
            return
        scheduled = call.get('schedule')
        if isinstance(scheduled, dict):
            try:
                self.handler_of(scheduled)
            except KeyError:
                sent(connection, {'refused': 'no handler answers the scheduled request kind'})
                return
            if scheduled.get('kind', RUN_KIND) == RUN_KIND and not (isinstance(scheduled.get('fields'), dict) and isinstance(scheduled.get('runs'), list)):
                sent(connection, {'refused': 'a scheduled request of the kind run has fields and runs'})
                return
            with self.guard:
                self.active += 1
            sent(connection, {'scheduled': True})
            threading.Thread(target=self.run_scheduled, args=(scheduled,), daemon=True).start()
            return
        try:
            self.handler_of(call)
        except KeyError:
            sent(connection, {'refused': 'no handler answers that kind of request'})
            return
        if call.get('kind', RUN_KIND) == RUN_KIND and not (isinstance(call.get('fields'), dict) and isinstance(call.get('runs'), list)):
            sent(connection, {'refused': 'a request of the kind run has fields and runs'})
            return
        if gone(connection):
            return
        connection.settimeout(None)
        sent(connection, {'taken': True})
        started = time.monotonic()
        answer = self.run(call, lambda: self.fetch_stdin(connection))
        sent(connection, answer)
        spent = time.monotonic() - started
        if spent > SLOW_SECONDS:
            self.note(f"{spent:.1f}s for a request of kind {call.get('kind', RUN_KIND)}")

    def run_scheduled(self, call: dict) -> None:
        try:
            self.run(call, lambda: '')
        finally:
            with self.guard:
                self.active -= 1
                self.last = time.monotonic()

    def fetch_stdin(self, connection) -> str:
        """The client's standard input, asked for when a run first reads it: the client reads it then, not before."""
        sent(connection, {'need': 'stdin'})
        try:
            reply = json.loads(read_line(connection))
        except ValueError:
            return ''
        return reply.get('stdin', '') if isinstance(reply, dict) and isinstance(reply.get('stdin', ''), str) else ''

    def note(self, message: str) -> None:
        """A line in `slow.log` beside the state file, for the next person who wonders why a call took long."""
        try:
            with self.guard, host_path_at(folder(self.top), URI_Path(SLOW_LOG)).open('a', encoding='utf-8') as log:
                log.write(f"{time.strftime('%Y-%m-%dT%H:%M:%S')} {message}\n")
        except OSError:
            pass

    def serve(self, idle: float, *, port: int=0, publish: bool=True, after_listen=None) -> None:
        listener = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        listener.bind(('127.0.0.1', port))
        listener.listen(64)
        if after_listen is not None:
            after_listen()
        listener.settimeout(TICK_SECONDS)
        if publish:
            write_state(self.top, listener.getsockname()[1], self.token, None)
        try:
            while not self.stopping:
                try:
                    connection, _ = listener.accept()
                except socket.timeout:
                    with self.guard:
                        quiet = idle >= 0 and self.answered > 0 and self.active == 0 and (idle == 0 or time.monotonic() - self.last >= idle)
                    if quiet or (publish and not ours(self.top, self.token)):
                        return
                    continue
                threading.Thread(target=self.handle, args=(connection,), daemon=True).start()
        finally:
            listener.close()
            while self.active:
                time.sleep(0.05)

def serve_forever() -> int:
    """Run the single resident process that owns the CLI and MCP listeners and request handlers."""
    return import_module('bundles.memar.services.resident.services.gateway').serve_forever()

def run(args: argparse.Namespace) -> int:
    return serve_forever()
