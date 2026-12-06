#!/usr/bin/env python3
# For license and copyright information please see the LEGAL file in the code repository

"""Tests for the shared resident, request isolation, and in-process dispatch.

    python bundles/memar/services/resident/tests/resident.py

The installed artifact, direct-root startup and process display name are exercised by
`targets/python/tests/release.py`'s real build test. These tests isolate their resident
locator so they never contact or stop another session's server.
"""
from __future__ import annotations
TIER = 'system'
BUDGET_SECONDS = 150
import json
import os
import socket
import subprocess
import sys
import tempfile
import threading
import time
import types
import unittest
from pathlib import Path
TESTS = Path(__file__).resolve().parent
TOP = next(p for p in TESTS.parents if (p / 'modules-plugable').is_dir() and (p / 'bundles').is_dir())
SERVER = TOP / 'bundles' / 'memar'
FACE = TOP / 'bundles' / 'memar_adaptor' / 'cli'
for folder in (TOP, FACE, SERVER, SERVER / 'services'):
    if str(folder) not in sys.path:
        sys.path.insert(0, str(folder))
from importlib import import_module
_scratch = import_module('modules.process.test.services.test_scratch')
remove_tree = _scratch.remove_tree
suite_scratch = _scratch.suite_scratch
sys.dont_write_bytecode = True
ROUTER = FACE / 'memar'


def environment(state: Path, *, server_idle: int=-1) -> dict:
    found = {key: value for key, value in os.environ.items()
             if key not in ('MEMAR_APP', 'MEMAR_SERVER', 'MEMAR_SERVER_STATE', 'MEMAR_SERVER_IDLE')}
    found.update(MEMAR_REPO=str(TOP), MEMAR_SERVER_STATE=str(state),
                 MEMAR_SERVER_IDLE=str(server_idle), MEMAR_RELEASE_MIGRATION_DISABLED='1')
    return found


def cli(argv: list[str], env: dict, input: bytes | None=None) -> subprocess.CompletedProcess:
    return subprocess.run([sys.executable, str(ROUTER), *argv], env=env, stdin=subprocess.DEVNULL if input is None else None,
                          input=input, capture_output=True, timeout=120)


def state_file(state: Path) -> dict | None:
    try:
        return json.loads((state / 'state.json').read_text(encoding='utf-8'))
    except (OSError, ValueError):
        return None


def wait_for(check, seconds: float=30.0):
    end = time.monotonic() + seconds
    while time.monotonic() < end:
        found = check()
        if found:
            return found
        time.sleep(0.2)
    return None


def stop(state: Path, env: dict) -> None:
    if state_file(state) is not None and cli(['resident_status'], env).returncode == 0:
        cli(['resident_stop'], env)
        wait_for(lambda: cli(['resident_status'], env).returncode != 0, 15)


class WithResident(unittest.TestCase):

    def setUp(self) -> None:
        self.state = Path(tempfile.mkdtemp(prefix='resident-', dir=suite_scratch()))
        self.env = environment(self.state)
        self.addCleanup(remove_tree, self.state)
        self.addCleanup(stop, self.state, self.env)

    def start(self, *, server_idle: int=-1) -> dict:
        self.env = environment(self.state, server_idle=server_idle)
        found = cli(['content_get_section', 'bundles/memar/memar.md', 'Abstract'], self.env)
        self.assertEqual(found.returncode, 0, found.stderr)
        state = wait_for(lambda: state_file(self.state))
        self.assertIsNotNone(state, 'the first call did not start the resident')
        return state

    def count(self) -> int:
        status = cli(['resident_status'], self.env)
        self.assertEqual(status.returncode, 0, status.stderr)
        return int(status.stdout.decode().split(' calls answered')[0].split(', ')[-1])


class ResidentServesConcurrentCalls(WithResident):

    def test_calls_have_their_own_context_and_reuse_the_resident(self) -> None:
        state = self.start()
        before = self.count()
        requests = [(['content_get_section', 'bundles/memar/memar.md', 'Abstract'], None)] * 8
        answers: list[tuple[list[str], subprocess.CompletedProcess]] = []
        guard = threading.Lock()

        def one(argv: list[str], data: bytes | None) -> None:
            result = cli(argv, self.env, data)
            with guard:
                answers.append((argv, result))

        threads = [threading.Thread(target=one, args=request) for request in requests]
        for thread in threads:
            thread.start()
        for thread in threads:
            thread.join(timeout=90)
        self.assertTrue(all(not thread.is_alive() for thread in threads))
        self.assertEqual(len(answers), len(requests))
        for argv, result in answers:
            self.assertEqual(result.returncode, 0, (argv, result.stderr))
            self.assertIn(b'## Abstract', result.stdout)
        after = cli(['resident_status'], self.env)
        self.assertEqual(after.returncode, 0, after.stderr)
        self.assertEqual(state['pid'], state_file(self.state)['pid'])
        self.assertEqual(self.count(), before + len(requests) + 2)
        self.assertIn('0 request processes', after.stdout.decode('utf-8'))

    def test_input_reaches_only_the_call_that_reads_it(self) -> None:
        self.start()
        target = self.state / 'piped.txt'
        result = cli(['text_write', '--create', str(target)], self.env, b'from a pipe\n')
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(target.read_text(encoding='utf-8').strip(), 'from a pipe')

class ResidentLifecycleIsIndependent(WithResident):

    def test_server_stays_resident_independently_of_invocation_execution(self) -> None:
        serve = import_module('bundles.memar.services.resident.services.serve')
        self.assertEqual(serve.IDLE_SECONDS, -1)
        self.assertEqual(serve.IDLE_ENV, 'MEMAR_SERVER_IDLE')
        state = self.start(server_idle=-1)
        time.sleep(2)
        self.assertIsNotNone(state_file(self.state))
        self.assertEqual(state['pid'], state_file(self.state)['pid'])

    def test_registered_handler_runs_in_the_resident_with_its_explicit_context(self) -> None:
        import unittest.mock
        serve = import_module('bundles.memar.services.resident.services.serve')
        resident = serve.Resident(top=TOP)
        seen = []
        resident.handlers = {'direct': types.SimpleNamespace(KIND='direct', answer=lambda call: seen.append(call) or {'stdout': call['stdin'], 'stderr': '', 'status': 0})}
        request = {'kind': 'direct', 'cwd': str(TOP), 'env': {'SCOPE': 'call'}, 'stdin': 'input', 'identity': 'rpc-7', 'session': 'mcp-a'}
        with unittest.mock.patch('subprocess.Popen', side_effect=AssertionError('ordinary invocation started a process')):
            answer = resident.run(request, lambda: 'unused')
        self.assertEqual(answer, {'stdout': 'input', 'stderr': '', 'status': 0})
        self.assertEqual(seen, [request])
        self.assertFalse(hasattr(resident, 'pool'))

    def test_gateway_invokes_loaded_handler_without_starting_a_backend_process(self) -> None:
        from unittest.mock import patch
        gateway = import_module('bundles.memar.services.resident.services.gateway').Gateway(TOP)
        request = {'kind': 'direct', 'fields': {}, 'runs': [], 'cwd': str(TOP), 'env': {}, 'stdin': ''}
        with patch('subprocess.Popen', side_effect=AssertionError('request execution started a process')):
            with patch.object(gateway.resident, 'run', return_value={'status': 0, 'stdout': '', 'stderr': ''}) as run:
                self.assertEqual(gateway.invoke(request), {'status': 0, 'stdout': '', 'stderr': ''})
        run.assert_called_once_with(request, unittest.mock.ANY)
        self.assertFalse(hasattr(gateway, 'backend'))

    def test_gateway_bounds_active_cli_connections_inside_the_resident(self) -> None:
        gateway_module = import_module('bundles.memar.services.resident.services.gateway')
        gateway = gateway_module.Gateway(TOP)
        gateway.connections_active = gateway_module.MAX_CONNECTIONS
        self.assertFalse(gateway._reserve_connection())
        gateway.connections_active -= 1
        self.assertTrue(gateway._reserve_connection())
        self.assertEqual(gateway.connections_active, gateway_module.MAX_CONNECTIONS)

    def test_http_update_schedules_one_release_handoff(self) -> None:
        from unittest.mock import Mock, patch
        gateway_module = import_module('bundles.memar.services.resident.services.gateway')
        gateway = gateway_module.Gateway(TOP)
        gateway.resident.release = 'old'
        thread = Mock()
        with patch.object(gateway_module.resident_client, 'current_release', return_value='new'), patch.object(gateway_module.threading, 'Thread', return_value=thread) as make_thread:
            gateway._maybe_schedule_http_release_handoff()
            gateway._maybe_schedule_http_release_handoff()
        self.assertTrue(gateway.stopping.is_set())
        self.assertEqual(make_thread.call_count, 1)
        thread.start.assert_called_once_with()

    def test_http_release_handoff_waits_until_both_faces_are_drained(self) -> None:
        from unittest.mock import patch
        gateway_module = import_module('bundles.memar.services.resident.services.gateway')
        gateway = gateway_module.Gateway(TOP)
        gateway.connections_active = 1
        gateway.http_active = 1

        def finish_calls(seconds):
            gateway.connections_active = 0
            gateway.http_active = 0

        with patch.object(gateway_module.time, 'sleep', side_effect=finish_calls), patch.object(gateway_module.resident_client, 'await_gateway', return_value=True) as await_gateway:
            gateway._replace_after_release_drain()
        await_gateway.assert_called_once_with(TOP)

    def test_gateway_terminates_and_reaps_its_owned_maintenance_children(self) -> None:
        from unittest.mock import Mock
        gateway_module = import_module('bundles.memar.services.resident.services.gateway')
        gateway = gateway_module.Gateway(TOP)
        child = Mock()
        child.poll.return_value = None
        child.wait.side_effect = [subprocess.TimeoutExpired('migration', 5), 0]
        gateway.maintenance_children.append(child)
        gateway._reap_maintenance_children()
        child.terminate.assert_called_once_with()
        child.kill.assert_called_once_with()
        child.wait.assert_has_calls([unittest.mock.call(timeout=5), unittest.mock.call()])
        self.assertEqual(gateway.maintenance_children, [])

    def test_http_context_uses_request_cwd_and_keeps_face_metadata_separate(self) -> None:
        gateway_module = import_module('bundles.memar.services.resident.services.gateway')
        context = gateway_module.http_invocation_context(
            {'_meta': {'cwd': 'C:/request/project'}},
            {'MEMAR_MCP_CWD': 'C:/configured/project', 'TASK_ENV': 'resident'},
            'C:/server', '127.0.0.1', 'session-9',
        )
        self.assertEqual(context, {
            'cwd': 'C:/request/project',
            'env': {'MEMAR_MCP_CWD': 'C:/configured/project', 'TASK_ENV': 'resident'},
            'stdin': '', 'identity': '127.0.0.1', 'session': 'session-9',
        })

    def test_http_default_cwd_precedence_is_configuration_repository_then_app_root(self) -> None:
        gateway_module = import_module('bundles.memar.services.resident.services.gateway')
        configured = gateway_module.http_invocation_context(
            {}, {'MEMAR_MCP_CWD': 'C:/configured', 'MEMAR_REPO': 'C:/repo'},
            'C:/process-working', '127.0.0.1', '',
        )
        repository = gateway_module.http_invocation_context(
            {}, {'MEMAR_REPO': 'C:/repo'}, 'C:/application-root',
            '127.0.0.1', '',
        )
        app_root = gateway_module.http_invocation_context(
            {}, {}, 'C:/application-root', '127.0.0.1', '',
        )
        self.assertEqual(configured['cwd'], 'C:/configured')
        self.assertEqual(repository['cwd'], 'C:/repo')
        self.assertEqual(app_root['cwd'], 'C:/application-root')

    def test_gateway_rejects_excess_http_requests_with_503_and_reaps_server_thread(self) -> None:
        from unittest.mock import patch
        gateway_module = import_module('bundles.memar.services.resident.services.gateway')
        endpoint = import_module('machine.mcp_endpoint')
        gateway = gateway_module.Gateway(TOP)
        with socket.socket() as probe:
            probe.bind(('127.0.0.1', 0))
            port = probe.getsockname()[1]
        with patch.object(endpoint, 'port', return_value=port):
            server = gateway._start_http()
        for _ in range(gateway_module.MAX_CONNECTIONS):
            self.assertTrue(gateway.http_slots.acquire(blocking=False))
        try:
            with socket.create_connection(('127.0.0.1', port), timeout=3) as connection:
                connection.sendall(b'POST /mcp HTTP/1.1\r\nHost: localhost\r\nContent-Length: 0\r\n\r\n')
                response = connection.recv(128)
            self.assertTrue(response.startswith(b'HTTP/1.1 503 Service Unavailable'))
        finally:
            for _ in range(gateway_module.MAX_CONNECTIONS):
                gateway.http_slots.release()
            server.shutdown()
            server.server_close()
            gateway.http_thread.join(timeout=5)
        self.assertFalse(gateway.http_thread.is_alive())

    def test_http_response_closes_idle_keep_alive_connection(self) -> None:
        import json
        from unittest.mock import patch
        gateway_module = import_module('bundles.memar.services.resident.services.gateway')
        endpoint = import_module('machine.mcp_endpoint')
        gateway = gateway_module.Gateway(TOP)
        with socket.socket() as probe:
            probe.bind(('127.0.0.1', 0))
            port = probe.getsockname()[1]
        with patch.object(endpoint, 'port', return_value=port):
            server = gateway._start_http()
        message = json.dumps({'jsonrpc': '2.0', 'id': 1, 'method': 'ping'}).encode('utf-8')
        request = (b'POST /mcp HTTP/1.1\r\nHost: localhost\r\nAuthorization: Bearer ' +
                   gateway.token.encode('ascii') + b'\r\nContent-Type: application/json\r\nContent-Length: ' +
                   str(len(message)).encode('ascii') + b'\r\n\r\n' + message)
        handoff_scheduled = threading.Event()
        try:
            with patch.object(gateway, 'invoke', return_value={'line': '{"jsonrpc":"2.0","id":1,"result":{}}'}), patch.object(gateway, '_maybe_schedule_http_release_handoff', side_effect=handoff_scheduled.set):
                with socket.create_connection(('127.0.0.1', port), timeout=3) as connection:
                    connection.sendall(request)
                    chunks = []
                    while True:
                        chunk = connection.recv(4096)
                        if not chunk:
                            break
                        chunks.append(chunk)
                    response = b''.join(chunks)
            self.assertIn(b'Connection: close', response)
            self.assertTrue(handoff_scheduled.is_set(), 'HTTP update did not schedule its post-response handoff')
        finally:
            server.shutdown()
            server.server_close()
            gateway.http_thread.join(timeout=5)
        self.assertFalse(gateway.http_thread.is_alive())

    def test_http_auth_uses_the_latest_token_published_in_the_shared_locator(self) -> None:
        import json
        from unittest.mock import patch
        gateway_module = import_module('bundles.memar.services.resident.services.gateway')
        endpoint = import_module('machine.mcp_endpoint')
        published = 'c' * 64
        with patch.object(gateway_module.resident_client, 'state_of', side_effect=[None, {'token': published}]), patch.object(endpoint, 'port') as endpoint_port:
            gateway = gateway_module.Gateway(TOP)
            with socket.socket() as probe:
                probe.bind(('127.0.0.1', 0))
                port = probe.getsockname()[1]
            endpoint_port.return_value = port
            server = gateway._start_http()
            message = json.dumps({'jsonrpc': '2.0', 'id': 1, 'method': 'ping'}).encode('utf-8')
            request = (b'POST /mcp HTTP/1.1\r\nHost: localhost\r\nAuthorization: Bearer ' +
                       published.encode('ascii') + b'\r\nContent-Type: application/json\r\nContent-Length: ' +
                       str(len(message)).encode('ascii') + b'\r\n\r\n' + message)
            try:
                with patch.object(gateway, 'invoke', return_value={'line': '{"jsonrpc":"2.0","id":1,"result":{}}'}):
                    with socket.create_connection(('127.0.0.1', port), timeout=3) as connection:
                        connection.sendall(request)
                        response = connection.recv(4096)
                self.assertTrue(response.startswith(b'HTTP/1.1 200'), response[:100])
            finally:
                server.shutdown()
                server.server_close()
                gateway.http_thread.join(timeout=5)

    def test_http_auth_reads_the_installed_locator_when_state_override_is_stale(self) -> None:
        import json
        from unittest.mock import patch
        gateway_module = import_module('bundles.memar.services.resident.services.gateway')
        endpoint = import_module('machine.mcp_endpoint')
        published = 'd' * 64
        with tempfile.TemporaryDirectory(dir=suite_scratch()) as scratch:
            app = Path(scratch) / 'app'
            locator = app / '.resident'
            locator.mkdir(parents=True)
            (locator / 'state.json').write_text(json.dumps({'token': published, 'port': 1}), encoding='utf-8')
            with patch.object(gateway_module.resident_client, 'state_of', return_value=None), \
                 patch.dict(gateway_module.os.environ, {'MEMAR_APP': str(app)}), \
                 patch.object(endpoint, 'port') as endpoint_port:
                gateway = gateway_module.Gateway(TOP)
                with socket.socket() as probe:
                    probe.bind(('127.0.0.1', 0))
                    port = probe.getsockname()[1]
                endpoint_port.return_value = port
                server = gateway._start_http()
                message = json.dumps({'jsonrpc': '2.0', 'id': 1, 'method': 'ping'}).encode('utf-8')
                request = (b'POST /mcp HTTP/1.1\r\nHost: localhost\r\nAuthorization: Bearer ' +
                           published.encode('ascii') + b'\r\nContent-Type: application/json\r\nContent-Length: ' +
                           str(len(message)).encode('ascii') + b'\r\n\r\n' + message)
                try:
                    with patch.object(gateway, 'invoke', return_value={'line': '{"jsonrpc":"2.0","id":1,"result":{}}'}):
                        with socket.create_connection(('127.0.0.1', port), timeout=3) as connection:
                            connection.sendall(request)
                            response = connection.recv(4096)
                    self.assertTrue(response.startswith(b'HTTP/1.1 200'), response[:100])
                finally:
                    server.shutdown()
                    server.server_close()
                    gateway.http_thread.join(timeout=5)

    def test_http_get_and_delete_answer_405_without_sse(self) -> None:
        from unittest.mock import patch
        gateway_module = import_module('bundles.memar.services.resident.services.gateway')
        endpoint = import_module('machine.mcp_endpoint')
        gateway = gateway_module.Gateway(TOP)
        with socket.socket() as probe:
            probe.bind(('127.0.0.1', 0))
            port = probe.getsockname()[1]
        with patch.object(endpoint, 'port', return_value=port):
            server = gateway._start_http()
        try:
            for method in (b'GET', b'DELETE'):
                with socket.create_connection(('127.0.0.1', port), timeout=3) as connection:
                    connection.sendall(method + b' /mcp HTTP/1.1\r\nHost: localhost\r\n\r\n')
                    response = connection.recv(4096)
                self.assertTrue(response.startswith(b'HTTP/1.1 405'), response[:80])
                self.assertIn(b'Allow: POST', response)
        finally:
            server.shutdown()
            server.server_close()
            gateway.http_thread.join(timeout=5)

    def test_capability_token_reuses_prior_state(self) -> None:
        from unittest.mock import patch
        gateway_module = import_module('bundles.memar.services.resident.services.gateway')
        prior = 'a' * 64
        with patch.object(gateway_module.resident_client, 'state_of', return_value={'port': 1, 'token': prior}):
            self.assertEqual(gateway_module.capability_token(TOP), prior)
        with patch.object(gateway_module.resident_client, 'state_of', return_value=None):
            minted = gateway_module.capability_token(TOP)
        self.assertEqual(len(minted), 64)
        self.assertNotEqual(minted, prior)


if __name__ == '__main__':
    unittest.main()
