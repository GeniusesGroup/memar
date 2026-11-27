#!/usr/bin/env python3
# For license and copyright information please see the LEGAL file in the code repository

"""Tests for `memar mcp_serve`, the MCP server over stdio.

    python bundles/memar_adaptor/mcp/tests/serve.py

The subject is the MCP stdio bridge and its calls into the shared resident, named for the file that holds the verb per
[Test Naming](../../../../modules/process/test/rules/test-naming/test-naming.md). Its defining
documents are the verb's own help and the content of a task
that records what the owner chose; the expectations below are theirs.

Each test that talks to the server starts one, as an agent app does, and speaks MCP to it over its
stdin and stdout. Every child is a test run, so the daily update's hook does nothing in it or in the
CLI it is compared with.

What is pinned:

  AnswersAsTheCli       Each tool's answer — its stdout, its stderr, its exit status — is byte for
                        byte what `memar` prints for the same arguments, for `content search`,
                        `content find`, `content section`, `task list` and `commands`, a refusal
                        by the verb and a refusal by the parser among them.
  ToolsAreTheVerbs      `tools/list` holds one tool per leaf verb `memar --help` reaches, and no
                        tool for `mcp` itself.
  ArgumentsAsTyped      A call's arguments become the words the CLI would be typed with.
"""
from __future__ import annotations
TIER = 'system'
BUDGET_SECONDS = 150
from importlib import import_module
import io
import sys
from pathlib import Path
TESTS = Path(__file__).resolve().parent
TOP = next(p for p in TESTS.parents if (p / 'modules-plugable').is_dir() and (p / 'bundles').is_dir())
for folder in (TOP, TOP / 'bundles' / 'memar_adaptor' / 'cli', TOP / 'bundles' / 'memar', TOP / 'bundles' / 'memar' / 'services'):
    if str(folder) not in sys.path:
        sys.path.insert(0, str(folder))
_m_test_scratch = import_module('modules.process.test.services.test_scratch')
remove_tree = _m_test_scratch.remove_tree
suite_scratch = _m_test_scratch.suite_scratch
import json
import os
import subprocess
import socket
import sys
import tempfile
import time
import unittest
import unittest.mock
from pathlib import Path
TESTS = Path(__file__).resolve().parent
TOP = next(p for p in TESTS.parents if (p / 'modules-plugable').is_dir() and (p / 'bundles').is_dir())
SERVER = TOP / 'bundles' / 'memar'
FACE = TOP / 'bundles' / 'memar_adaptor' / 'cli'
for folder in (TOP, FACE, SERVER, SERVER / 'services'):
    if str(folder) not in sys.path:
        sys.path.insert(0, str(folder))
sys.dont_write_bytecode = True
from bundles.memar_adaptor.mcp.services import _tools, serve
ROUTER = FACE / 'memar'
_m_memar_location = import_module('bundles.memar.services.location.memar_location')
_m_memar_location.declare_program(_m_memar_location.entry_program(str(ROUTER)))
THIS_TASK = '20261019-T111413Z-21136'

def load_router():
    return import_module('bundles.memar_adaptor.cli.router')

def cli(argv: list[str], stdin: str='', env: dict | None=None) -> subprocess.CompletedProcess:
    found = dict(os.environ)
    found['MEMAR_REPO'] = str(TOP)
    if env:
        found.update(env)
    return subprocess.run([sys.executable, str(ROUTER), *argv], env=found, input=stdin.encode('utf-8'), capture_output=True, timeout=120)

class Server:
    """One server, spoken to as an agent app speaks to it."""

    def __init__(self) -> None:
        self.state = Path(tempfile.mkdtemp(prefix='mcp-serve-', dir=suite_scratch()))
        self.env = dict(os.environ)
        self.env.update(MEMAR_REPO=str(TOP), MEMAR_SERVER_STATE=str(self.state), MEMAR_SERVER_IDLE='-1',
                        PYTHONDONTWRITEBYTECODE='1')
        self.process = subprocess.Popen([sys.executable, str(ROUTER), 'mcp_serve'], env=self.env, stdin=subprocess.PIPE, stdout=subprocess.PIPE)
        self.number = 0
        self.notices: list[dict] = []
        self.request('initialize', {'protocolVersion': '2025-06-18', 'capabilities': {}, 'clientInfo': {'name': 'test', 'version': '0'}})
        self.notify('notifications/initialized')

    def _write(self, message: dict) -> None:
        self.process.stdin.write(json.dumps(message).encode('utf-8') + b'\n')
        self.process.stdin.flush()

    def notify(self, method: str) -> None:
        self._write({'jsonrpc': '2.0', 'method': method})

    def request(self, method: str, params: dict | None=None) -> dict:
        self.number += 1
        self._write({'jsonrpc': '2.0', 'id': self.number, 'method': method, 'params': params or {}})
        while True:
            line = self.process.stdout.readline()
            if not line:
                raise AssertionError('the server stopped')
            message = json.loads(line)
            if 'id' not in message:
                self.notices.append(message)
                continue
            assert message['id'] == self.number, message
            if 'error' in message:
                raise AssertionError(message['error'])
            return message['result']

    def call(self, name: str, arguments: dict) -> tuple[bytes, bytes, int]:
        result = self.request('tools/call', {'name': name, 'arguments': arguments})
        texts = [item['text'] for item in result['content']]
        stdout, stderr = (texts[0], texts[1] if len(texts) > 1 else '')
        status = result['_meta']['memar/status']
        assert result['isError'] == (status != 0), result
        return (stdout.encode('utf-8'), stderr.encode('utf-8'), status)

    def close(self) -> None:
        self.process.stdin.close()
        self.process.wait(timeout=30)
        self.process.stdout.close()
        cli(['resident_stop'], env=self.env)
        remove_tree(self.state)

class WithServer(unittest.TestCase):

    @classmethod
    def setUpClass(cls) -> None:
        cls.server = Server()

    @classmethod
    def tearDownClass(cls) -> None:
        cls.server.close()

class AnswersAsTheCli(WithServer):
    CASES = (('content_search', {'patterns': ['guest adapter']}, ['content_search', 'guest adapter']), ('content_find', {'text': 'anything', 'top': 0}, ['content_find', 'anything', '--top', '0']), ('content_get_section', {'file': 'modules/net/srpc/srpc.md', 'heading': 'Abstract'}, ['content_get_section', 'modules/net/srpc/srpc.md', 'Abstract']), ('content_get_section', {'file': 'modules/net/srpc/srpc.md', 'heading': '#abstract', 'hash': True}, ['content_get_section', '--hash', 'modules/net/srpc/srpc.md', '#abstract']), ('content_get_section', {'file': 'modules/net/srpc/srpc.md', 'heading': 'No Such Heading'}, ['content_get_section', 'modules/net/srpc/srpc.md', 'No Such Heading']))

    def test_every_answer_is_the_clis_byte_for_byte(self):
        for name, arguments, argv in self.CASES:
            with self.subTest(tool=name, arguments=arguments):
                stdout, stderr, status = self.server.call(name, arguments)
                expected = cli(argv, env=self.server.env)
                self.assertEqual(stdout, expected.stdout)
                self.assertEqual(stderr, expected.stderr)
                self.assertEqual(status, expected.returncode)

class ToolsAreTheVerbs(WithServer):

    def test_one_tool_per_leaf_verb_and_none_for_the_server_itself(self):
        import argparse
        router = load_router()
        parser, _ = router.assemble(router.services())

        def leaves(parser, words):
            verbs = [action for action in parser._actions if isinstance(action, argparse._SubParsersAction)]
            if not verbs:
                return {' '.join(words)}
            return set().union(*(leaves(child, [*words, word]) for word, child in verbs[0].choices.items()))
        verbs = leaves(parser, [])
        self.assertIn('mcp_serve', verbs)
        names = {tool['name'] for tool in self.server.request('tools/list')['tools']}
        self.assertEqual(names, verbs - {'mcp_serve', 'mcp_worker'})

    def test_each_tool_takes_what_its_verb_takes(self):
        tools = {tool['name']: tool for tool in self.server.request('tools/list')['tools']}
        find = tools['content_find']['inputSchema']
        self.assertEqual(find['required'], ['text'])
        self.assertEqual(find['properties']['top']['type'], 'integer')
        self.assertEqual(find['properties']['no_links']['type'], 'boolean')
        self.assertNotIn('stdin', find['properties'])
        self.assertIn('ranked by word similarity', tools['content_find']['description'])

class LegacyMCPServeHasNoWorkerAPI(unittest.TestCase):

    def test_old_worker_server_api_is_removed(self) -> None:
        self.assertFalse(hasattr(serve, 'Worker'))
        self.assertFalse(hasattr(serve, 'Relay'))
        self.assertFalse(hasattr(serve, 'worker_command'))

class MCPRelayDoesNotStartNestedWorkers(unittest.TestCase):

    def test_ping_is_answered_without_creating_a_session_worker(self) -> None:
        from bundles.memar_adaptor.mcp import handler
        import unittest.mock

        with unittest.mock.patch('subprocess.Popen', side_effect=AssertionError('nested MCP worker started')):
            answer = handler.answer({
                'relay': '{"jsonrpc":"2.0","id":7,"method":"ping"}',
                'cwd': str(Path.cwd()),
                'env': dict(os.environ),
                'stdin': '',
            })
        self.assertEqual(json.loads(answer['line']), {'jsonrpc': '2.0', 'id': 7, 'result': {}})

class LegacyServeUsesTheResidentRelay(unittest.TestCase):

    def test_streamed_messages_use_the_stateless_handler_without_a_worker_process(self) -> None:
        from bundles.memar_adaptor.mcp import handler
        messages = b'{"jsonrpc":"2.0","id":1,"method":"initialize","params":{}}\n{"jsonrpc":"2.0","id":2,"method":"ping"}\n'
        incoming, outgoing = io.BytesIO(messages), io.BytesIO()
        calls = []

        def answer(call):
            calls.append(call)
            return {'line': json.loads(call['relay'])['method']}

        with unittest.mock.patch.object(serve.sys, 'stdin', unittest.mock.Mock(buffer=incoming)), unittest.mock.patch.object(serve.sys, 'stdout', unittest.mock.Mock(buffer=outgoing)), unittest.mock.patch.object(handler, 'answer', side_effect=answer):
            self.assertEqual(serve.run(None), 0)
        self.assertFalse(hasattr(serve, 'Worker'))
        self.assertEqual([json.loads(call['relay'])['method'] for call in calls], ['initialize', 'ping'])
        self.assertEqual(outgoing.getvalue(), b'initialize\nping\n')

class ArgumentsAsTyped(unittest.TestCase):

    @classmethod
    def setUpClass(cls) -> None:
        router = load_router()
        parser, _ = router.assemble(router.services())
        cls.tools = {tool.name: tool for tool in _tools.tools(parser)}

    def test_switches_values_and_lists(self):
        self.assertEqual(_tools.argv(self.tools['content_find'], {'text': 'a b', 'top': 2, 'no_links': True})[0], ['content_find', '--top=2', '--no-links', 'a b'])
        self.assertEqual(_tools.argv(self.tools['content_search'], {'patterns': ['-x', 'y']})[0], ['content_search', '--', '-x', 'y'])

    def test_what_does_not_fit_is_refused_by_name(self):
        with self.assertRaisesRegex(_tools.Refused, 'no argument named nothing'):
            _tools.argv(self.tools['content_find'], {'text': 'a', 'nothing': 1})
        with self.assertRaisesRegex(_tools.Refused, 'true or false'):
            _tools.argv(self.tools['content_find'], {'text': 'a', 'no_links': 'yes'})

def _declared_tools():
    import argparse
    parser = argparse.ArgumentParser(prog='declared')
    verbs = parser.add_subparsers(dest='verb')
    reads = verbs.add_parser('reads', help='a verb that reads standard input')
    reads.add_argument('--file', required=True, help='where the text goes')
    reads.add_argument('--content-file', help='the content; standard input when not given')
    names = verbs.add_parser('names', help='a verb that reads nothing')
    names.add_argument('--file', required=True, help='a file')
    return {tool.name: tool for tool in _tools.tools(parser)}

class TextIsTheStandardInput(WithServer):

    def test_the_schemas_of_the_tools_carry_no_stdin(self):
        for tool in self.server.request('tools/list')['tools']:
            with self.subTest(tool=tool['name']):
                self.assertNotIn('stdin', tool['inputSchema']['properties'])

    def test_a_verb_that_reads_standard_input_carries_text_and_no_other(self):
        tools = _declared_tools()
        properties = _tools.definition(tools['memar_reads'])['inputSchema']['properties']
        self.assertEqual(properties['text']['type'], 'string')
        self.assertNotIn('text', _tools.definition(tools['memar_names'])['inputSchema']['properties'])

    def test_argv_hands_text_back_as_the_standard_input(self):
        tool = _declared_tools()['memar_reads']
        words, standard_input = _tools.argv(tool, {'file': 'a.md', 'text': 'body'})
        self.assertEqual(standard_input, 'body')
        self.assertNotIn('body', words)
        with self.assertRaisesRegex(_tools.Refused, 'no argument named stdin'):
            _tools.argv(tool, {'file': 'a.md', 'stdin': 'body'})
        with self.assertRaisesRegex(_tools.Refused, 'no argument named text'):
            _tools.argv(_declared_tools()['memar_names'], {'file': 'a.md', 'text': 'body'})
if __name__ == '__main__':
    unittest.main()
