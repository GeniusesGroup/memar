#!/usr/bin/env python3
# For license and copyright information please see the LEGAL file in the code repository

from __future__ import annotations

import json
import os
from functools import lru_cache
from importlib import import_module

KIND = 'relay'
SERVER = {'name': 'memar', 'title': 'Memar', 'version': 'provisional'}
PROTOCOL_VERSIONS = ('2025-06-18', '2025-03-26', '2024-11-05')
METHOD_NOT_FOUND = -32601
INVALID_PARAMS = -32602
INTERNAL_ERROR = -32603
PARSE_ERROR = -32700
INVALID_REQUEST = -32600
INITIALIZE = 'initialize'
INITIALIZED = 'notifications/initialized'
RUN = 'memar/run'
STATUS = 'memar/status'


@lru_cache(maxsize=1)
def _tools():
    router = import_module('bundles.memar_adaptor.cli.router')
    module = import_module('bundles.memar_adaptor.mcp.services._tools')
    command = import_module('bundles.memar_adaptor.mcp.mcp').COMMAND
    parser, _ = router.assemble(router.services())
    return module, {tool.name: tool for tool in module.tools(parser, left_out=(command,))}


def answer(call: dict) -> dict:
    context = {
        'cwd': call.get('cwd') or str(Path.cwd()),
        'env': call.get('env') if isinstance(call.get('env'), dict) else dict(os.environ),
        'stdin': call.get('stdin', ''),
    }
    return {'line': _reply(call.get('relay', ''), context)}


def _reply(line: str, context: dict) -> str | None:
    try:
        message = json.loads(line)
    except ValueError:
        return _encoded({'jsonrpc': '2.0', 'id': None, 'error': {'code': PARSE_ERROR, 'message': 'not a JSON-RPC message'}})
    if not isinstance(message, dict) or message.get('jsonrpc') != '2.0' or not isinstance(message.get('method'), str):
        return _encoded({'jsonrpc': '2.0', 'id': None, 'error': {'code': INVALID_REQUEST, 'message': 'send one JSON-RPC message a line'}})
    if 'id' not in message:
        return None
    identity = message['id']
    method = message['method']
    params = message.get('params') or {}
    try:
        result = _result(method, params, context)
    except LookupError as missing:
        return _encoded({'jsonrpc': '2.0', 'id': identity, 'error': {'code': METHOD_NOT_FOUND, 'message': str(missing)}})
    except ValueError as refused:
        _, tools = _tools()
        module = import_module('bundles.memar_adaptor.mcp.services._tools')
        if isinstance(refused, module.Refused):
            return _encoded({'jsonrpc': '2.0', 'id': identity, 'error': {'code': INVALID_PARAMS, 'message': str(refused)}})
        return _encoded({'jsonrpc': '2.0', 'id': identity, 'error': {'code': INVALID_REQUEST, 'message': str(refused)}})
    except Exception as failure:
        return _encoded({'jsonrpc': '2.0', 'id': identity, 'error': {'code': INTERNAL_ERROR, 'message': f'{type(failure).__name__}: {failure}'}})
    return _encoded({'jsonrpc': '2.0', 'id': identity, 'result': result})


def _encoded(message: dict) -> str:
    return json.dumps(message, ensure_ascii=False, separators=(',', ':'))


def _result(method: str, params: dict, context: dict) -> dict:
    if not isinstance(params, dict):
        raise ValueError('the params of a request are an object')
    tools_module, tools = _tools()
    if method == INITIALIZE:
        asked = params.get('protocolVersion')
        catalog = next((tool.name for tool in tools.values() if getattr(tool.parser, '_memar_legacy_words', ()) == ('commands',)), '')
        version = asked if asked in PROTOCOL_VERSIONS else PROTOCOL_VERSIONS[0]
        return {'protocolVersion': version, 'capabilities': {'tools': {}}, 'serverInfo': SERVER, 'instructions': f"Each tool has the same call name as the `memar` CLI and answers as it does. A tool's description holds its help; call it directly. The tool `{catalog}` lists the services."}
    if method == 'ping':
        return {}
    if method == 'tools/list':
        return {'tools': [tools_module.definition(tool) for tool in tools.values()]}
    if method == 'tools/call':
        tool = tools.get(params.get('name'))
        if tool is None:
            raise tools_module.Refused(f"no tool is named {params.get('name')!r}")
        argv, stdin = tools_module.argv(tool, params.get('arguments') or {})
        cli_handler = import_module('bundles.memar_adaptor.cli.handler')
        answer = cli_handler.answer({'argv': argv, **context, 'stdin': stdin})
        result = {'content': [{'type': 'text', 'text': answer['stdout']}], 'isError': answer['status'] != 0, '_meta': {STATUS: answer['status']}}
        if answer['stderr']:
            result['content'].append({'type': 'text', 'text': answer['stderr']})
        return result
    if method == RUN:
        dispatch = import_module('bundles.memar.services.dispatch.dispatch')
        return dispatch.handle(params)
    if method == STATUS:
        resident = import_module('machine.resident')
        location = import_module('machine.env_location')
        storage = import_module('bundles.memar_adaptor.fs.services.storage')
        root = context['env'].get(location.REPO_VARIABLE, context['cwd'])
        top = storage.host_path_at(root, storage.URI_Path(''))
        state = resident.state_of(top)
        if state is None:
            return {'running': False}
        return {'running': resident.ask(top, {'ping': True}) is not None}
    raise LookupError(f'this server has no method {method!r}')
