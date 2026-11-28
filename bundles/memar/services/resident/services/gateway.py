#!/usr/bin/env python3
# For license and copyright information please see the LEGAL file in the code repository

"""The resident server: one process owns local CLI and authenticated MCP HTTP ingress."""

from __future__ import annotations

import hmac
import json
import os
import secrets
import socket
import sys
import threading
import time
from importlib import import_module
from pathlib import Path
from bundles.memar_adaptor.fs.services.storage import Host_Path, URI_Path, Storage_File, host_path_at

from machine import resident as resident_client

START_SECONDS = 60
REQUEST_SECONDS = 30
IDLE_ENV = "MEMAR_SERVER_IDLE"
IDLE_DEFAULT = -1.0
MAX_CONNECTIONS = 64


def _root() -> Host_Path:
    locations = import_module("machine.env_location")
    if getattr(sys, "frozen", False):
        candidate = Host_Path(Path(sys.executable).resolve().parents[1])
        configured = os.environ.get(locations.APP_VARIABLE, "").strip()
        if configured and Host_Path(Path(configured).expanduser().resolve()) != candidate:
            raise RuntimeError(f"installed Memar executable is outside {locations.APP_VARIABLE} releases: {sys.executable}")
        return candidate
    executable = Path(sys.argv[0]).resolve()
    for source in executable.parents:
        root = Host_Path(source)
        if host_path_at(root, URI_Path("bundles/memar/manifest.yaml")).is_file():
            return root
    try:
        application = locations.application_location(locations.URI_Path(''))
        if host_path_at(application, URI_Path("current")).is_file():
            return application
    except (Exception, SystemExit):
        pass
    location = import_module("bundles.memar.services.location.memar_location")
    return location.workspace_location(location.URI_Path(''))


def _sent(connection: socket.socket, message: dict) -> None:
    connection.sendall(json.dumps(message, ensure_ascii=False).encode("utf-8") + b"\n")


def http_invocation_context(message: dict, environment: dict[str, str], working: str,
                            identity: str, session: str) -> dict:
    metadata = message.get("_meta")
    requested = metadata.get("cwd") if isinstance(metadata, dict) else None
    configured = environment.get("MEMAR_MCP_CWD")
    location = import_module("machine.env_location")
    repository = environment.get(location.REPO_VARIABLE)
    cwd = requested if isinstance(requested, str) and requested.strip() else configured or repository or working
    return {"cwd": cwd, "env": dict(environment), "stdin": "", "identity": identity, "session": session}


class Gateway:
    """A resident with request handlers and caches loaded in this same process."""

    def __init__(self, root: Host_Path) -> None:
        from bundles.memar.services.resident.services.serve import Resident

        self.root = root
        self.token = secrets.token_hex(32)
        self.resident = Resident(root, self.token)
        self.listener: socket.socket | None = None
        self.http_server = None
        self.http_thread: threading.Thread | None = None
        self.release_migration_thread: threading.Thread | None = None
        self.maintenance_children: list[object] = []
        self.lock = threading.Lock()
        self.calls = 0
        self.connections_active = 0
        self.http_active = 0
        self.http_slots = threading.BoundedSemaphore(MAX_CONNECTIONS)
        try:
            self.idle = float(os.environ.get(IDLE_ENV, str(IDLE_DEFAULT)))
        except ValueError:
            self.idle = IDLE_DEFAULT
        self.last_activity = time.monotonic()
        self.stopping = threading.Event()

    def invoke(self, call: dict, fetch_stdin=None) -> dict | None:
        with self.lock:
            self.calls += 1
        return self.resident.run(call, fetch_stdin or (lambda: ""))

    def handle_connection(self, connection: socket.socket) -> None:
        with connection:
            connection.settimeout(REQUEST_SECONDS)
            line = resident_client.read_line(connection)
            try:
                call = json.loads(line)
            except ValueError:
                call = None
            if not isinstance(call, dict) or not hmac.compare_digest(str(call.get("token", "")), self.token):
                _sent(connection, {"refused": "not allowed"})
                return
            call.pop("token", None)
            if call.get("ping"):
                _sent(connection, {"pid": os.getpid(), "calls": self.calls, "workers": 0})
                return
            if call.get("stop"):
                _sent(connection, {"stopped": True})
                self.stopping.set()
                return
            try:
                _sent(connection, {"taken": True})
                connection.settimeout(None)
                answer = self.invoke(call, lambda: self._fetch_stdin(connection))
                _sent(connection, answer or {"failed": "the resident did not answer; the call was not retried"})
            except Exception as failure:
                _sent(connection, {"failed": f"{type(failure).__name__}: {failure}; the call was not retried"})

    def _handle_connection(self, connection: socket.socket) -> None:
        try:
            self.handle_connection(connection)
        except Exception as failure:
            print(f"memar: resident request failed: {type(failure).__name__}: {failure}", file=sys.stderr, flush=True)
        finally:
            with self.lock:
                self.connections_active = max(0, self.connections_active - 1)
                self.last_activity = time.monotonic()

    def _reserve_connection(self) -> bool:
        with self.lock:
            if self.connections_active >= MAX_CONNECTIONS:
                return False
            self.connections_active += 1
            return True

    @staticmethod
    def _fetch_stdin(connection: socket.socket) -> str:
        _sent(connection, {"need": "stdin"})
        try:
            answer = json.loads(resident_client.read_line(connection))
        except ValueError:
            return ""
        return answer.get("stdin", "") if isinstance(answer, dict) else ""

    def _debug(self, message: str) -> None:
        if os.environ.get("MEMAR_DIAGNOSTICS") != "1":
            return
        try:
            from bundles.memar.services.resident.services.serve import folder
            path = host_path_at(folder(self.root), URI_Path("gateway.log"))
            Storage_File(path).append_bytes(f"{time.strftime('%Y-%m-%dT%H:%M:%S')} {message}\n".encode("utf-8"))
        except OSError:
            pass

    def _start_http(self):
        """Bind the authenticated MCP endpoint in the resident process."""
        from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
        from machine import mcp_endpoint

        capability = self.token
        server_owner = self

        class Handler(BaseHTTPRequestHandler):
            protocol_version = "HTTP/1.1"

            def do_POST(self):
                self.close_connection = True
                if self.path != mcp_endpoint.PATH:
                    self.send_error(404)
                    return
                authorization = self.headers.get("Authorization", "")
                supplied = authorization[7:] if authorization.startswith("Bearer ") else ""
                if not hmac.compare_digest(supplied, capability):
                    self.send_error(401)
                    return
                try:
                    size = int(self.headers.get("Content-Length", "-1"))
                    if size < 0 or size > 64 * 1024 * 1024:
                        self.send_error(413)
                        return
                    message = json.loads(self.rfile.read(size))
                    if not isinstance(message, dict):
                        raise ValueError("an MCP request is a JSON object")
                    context = http_invocation_context(message, dict(os.environ), str(server_owner.root),
                                                      self.client_address[0], self.headers.get("Mcp-Session-Id", ""))
                    answer = server_owner.invoke({"kind": "relay", "relay": json.dumps(message, ensure_ascii=False), **context})
                    line = answer.get("line") if isinstance(answer, dict) else None
                    payload = line.encode("utf-8") if line is not None else b""
                    self.send_response(200 if payload else 202)
                    if payload:
                        self.send_header("Content-Type", "application/json")
                    self.send_header("Content-Length", str(len(payload)))
                    self.send_header("Connection", "close")
                    self.send_header("Cache-Control", "no-store")
                    self.end_headers()
                    if payload:
                        self.wfile.write(payload)
                except Exception as failure:
                    payload = json.dumps({"jsonrpc": "2.0", "id": None,
                                          "error": {"code": -32603,
                                                    "message": f"{type(failure).__name__}: {failure}"}},
                                         ensure_ascii=False).encode("utf-8")
                    self.send_response(500)
                    self.send_header("Content-Type", "application/json")
                    self.send_header("Content-Length", str(len(payload)))
                    self.send_header("Connection", "close")
                    self.end_headers()
                    self.wfile.write(payload)

            def log_message(self, format, *args):
                return

        class BusyHandler(BaseHTTPRequestHandler):
            protocol_version = "HTTP/1.1"

            def _busy(self):
                try:
                    size = min(max(0, int(self.headers.get("Content-Length", "0"))), 64 * 1024 * 1024)
                    if size:
                        self.rfile.read(size)
                except (ValueError, OSError):
                    pass
                self.send_response(503)
                self.send_header("Content-Length", "0")
                self.send_header("Connection", "close")
                self.end_headers()
                self.close_connection = True

            do_POST = _busy
            do_GET = _busy
            do_PUT = _busy
            do_DELETE = _busy
            do_OPTIONS = _busy

            def log_message(self, format, *args):
                return

        class Server(ThreadingHTTPServer):
            daemon_threads = False
            allow_reuse_address = True
            block_on_close = True

            def process_request(self, request, client_address):
                if not server_owner.http_slots.acquire(blocking=False):
                    try:
                        request.settimeout(REQUEST_SECONDS)
                        BusyHandler(request, client_address, self)
                    finally:
                        self.shutdown_request(request)
                    return
                with server_owner.lock:
                    server_owner.http_active += 1
                try:
                    super().process_request(request, client_address)
                except Exception:
                    server_owner.http_slots.release()
                    with server_owner.lock:
                        server_owner.http_active = max(0, server_owner.http_active - 1)
                    raise

            def process_request_thread(self, request, client_address):
                try:
                    super().process_request_thread(request, client_address)
                finally:
                    server_owner.http_slots.release()
                    with server_owner.lock:
                        server_owner.http_active = max(0, server_owner.http_active - 1)
                        server_owner.last_activity = time.monotonic()

        server = Server(("127.0.0.1", mcp_endpoint.port()), Handler)
        self.http_thread = threading.Thread(target=server.serve_forever, name="Memar-MCP-HTTP", daemon=True)
        self.http_thread.start()
        return server

    def _schedule_release_migration(self) -> None:
        if os.environ.get("MEMAR_RELEASE_MIGRATION_DISABLED") == "1":
            return

        def schedule() -> None:
            try:
                migration = import_module("bundles.memar.services.update.widgets.release-migration.release_migration")
                migration.schedule(launch=self._launch_maintenance_worker)
            except Exception as failure:
                print(f"memar: release migration scheduling will retry after restart: {failure}", file=sys.stderr)

        self.release_migration_thread = threading.Thread(
            target=schedule, name="Memar-release-migration-schedule", daemon=True,
        )
        self.release_migration_thread.start()

    def _launch_maintenance_worker(self, **request):
        """Launch a resumable maintenance child owned and reaped by this resident."""
        migration = import_module("bundles.memar.services.update.widgets.release-migration.migration_worker")
        child = migration.launch_worker(**request)
        with self.lock:
            self.maintenance_children.append(child)
        return child

    def _reap_maintenance_children(self) -> None:
        """Stop unfinished checkpointed migration children, then reap every child."""
        with self.lock:
            children, self.maintenance_children = self.maintenance_children, []
        for child in children:
            if child.poll() is None:
                child.terminate()
                try:
                    child.wait(timeout=5)
                except Exception:
                    child.kill()
                    child.wait()
            else:
                child.wait()

    def run(self) -> int:
        listener = None
        try:
            listener = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            listener.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
            listener.bind(("127.0.0.1", 0))
            listener.listen(64)
            listener.settimeout(0.25)
            self.listener = listener
            self.http_server = self._start_http()
            from bundles.memar.services.resident.services.serve import write_state, ours
            write_state(self.root, int(listener.getsockname()[1]), self.token, self.resident.release)
            self._schedule_release_migration()
            while not self.stopping.is_set():
                if not ours(self.root, self.token):
                    break
                try:
                    connection, _ = listener.accept()
                except socket.timeout:
                    with self.lock:
                        quiet = (self.idle >= 0 and self.calls > 0 and self.connections_active == 0 and self.http_active == 0 and
                                 (self.idle == 0 or time.monotonic() - self.last_activity >= self.idle))
                    if quiet:
                        break
                    continue
                if not self._reserve_connection():
                    try:
                        _sent(connection, {"busy": "resident is at capacity"})
                    finally:
                        connection.close()
                    continue
                threading.Thread(target=self._handle_connection, args=(connection,), daemon=True).start()
        finally:
            if listener is not None:
                listener.close()
            if self.http_server is not None:
                self.http_server.shutdown()
                self.http_server.server_close()
            if self.http_thread is not None:
                self.http_thread.join(timeout=5)
            while True:
                with self.lock:
                    if self.connections_active == 0:
                        break
                time.sleep(0.05)
            if self.release_migration_thread is not None:
                self.release_migration_thread.join()
            self._reap_maintenance_children()
        return 0


def serve_forever() -> int:
    root = _root()
    state = resident_client.state_of(root)
    if state is not None and resident_client.ask(root, {"ping": True}) is not None:
        print("memar: a resident server is already running", file=sys.stderr)
        return 0
    try:
        return Gateway(root).run()
    except (OSError, RuntimeError, ValueError) as failure:
        print(f"memar: could not start the resident server: {failure}", file=sys.stderr)
        return 1
