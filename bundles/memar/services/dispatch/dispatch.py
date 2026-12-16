#!/usr/bin/env python3
# For license and copyright information please see the LEGAL file in the code repository

from __future__ import annotations

import importlib
import io
import threading
from dataclasses import dataclass, field
from types import MappingProxyType
from types import SimpleNamespace
from typing import Any

from modules.process.scheduler.primitive.invocation import invoke_service, service_weight
from modules.process.scheduler.primitive.weight import checked_weight

FIELDS = 'fields'
RUNS = 'runs'
CWD = 'cwd'
ENV = 'env'
STDIN = 'stdin'
ARGV = 'argv'
class Refused(ValueError):
    pass


@dataclass(frozen=True)
class InvocationContext:
    """The immutable request context offered to a service invocation.

    Each invocation owns this context. Dispatch never installs it in process globals.
    """

    cwd: str
    env: Any
    stdin: Any
    stdout: Any
    stderr: Any
    identity: str | None = None
    session: str | None = None
    cancellation: threading.Event = field(default_factory=threading.Event)


def _load_run(ref: str):
    if ':' not in ref:
        raise Refused(f'run ref {ref!r} is module:attr')
    module_name, attr = ref.rsplit(':', 1)
    module = importlib.import_module(module_name)
    run = getattr(module, attr, None)
    if not callable(run):
        raise Refused(f'run ref {ref!r} is not callable')
    return run


def _checked(call: dict) -> dict:
    if not isinstance(call, dict):
        raise Refused('a Server_Call is an object')
    if ARGV in call:
        raise Refused('the server does not accept argv; a face sends fields and runs')
    fields = call.get(FIELDS)
    runs = call.get(RUNS)
    cwd = call.get(CWD)
    env = call.get(ENV)
    stdin = call.get(STDIN, '')
    # Server_Call data is caller-controlled; only a trusted authentication composition may attach a User.
    identity = None
    session = call.get('session')
    if not isinstance(fields, dict):
        raise Refused('fields is an object')
    if not isinstance(runs, list) or not all(isinstance(each, str) for each in runs):
        raise Refused('runs is a list of module:attr strings')
    if not isinstance(cwd, str):
        raise Refused('cwd is a folder path string')
    if not isinstance(env, dict):
        raise Refused('env is an object')
    if not isinstance(stdin, str) and not callable(stdin):
        raise Refused('stdin is text or a lazy input reader')
    if session is not None and not isinstance(session, str):
        raise Refused('session is text when present')
    return {'fields': fields, 'runs': runs, 'cwd': cwd, 'env': env, 'stdin': stdin,
            'identity': identity, 'session': session}


def handle(call: dict) -> dict[str, Any]:
    checked = _checked(call)
    args = SimpleNamespace(**checked['fields'])
    out, err = io.StringIO(), io.StringIO()
    input_stream = Input(checked['stdin'])
    context = InvocationContext(
        cwd=checked['cwd'],
        env=MappingProxyType({str(key): str(value) for key, value in checked['env'].items()}),
        stdin=input_stream,
        stdout=out,
        stderr=err,
        identity=checked['identity'],
        session=checked['session'],
    )
    args.context = context
    def run(context):
        for ref in checked['runs']:
            result = _load_run(ref)(args)
            if result:
                return int(result)
        return 0

    return invoke(context, run)


def invoke(context: InvocationContext, body) -> dict[str, Any]:
    """Run BODY with its explicit context and capture only that invocation's answer."""
    status = 0
    try:
        status = int(body(context) or 0)
    except SystemExit as stop:
        if stop.code is None:
            status = 0
        elif isinstance(stop.code, int):
            status = stop.code
        else:
            context.stderr.write(str(stop.code) + ('' if str(stop.code).endswith('\n') else '\n'))
            status = 1
    except Exception:
        import traceback
        traceback.print_exc(file=context.stderr)
        status = 1
    return {'status': status, 'stdout': context.stdout.getvalue(), 'stderr': context.stderr.getvalue()}


def invoke_admitted_registration(selected, request, identity, *, admission_request, admission_service):
    """Await Process Rule admission, then call Invoke on the Service in that selection.

    The route's codec has already decoded REQUEST. Identity must come from an
    authenticated application composition, never from request fields or a peer
    address. The caller cannot supply an admission response; only the Process
    Rule Service can produce one.
    """
    if selected is None:
        raise Refused('a selected Process Service registration is required')
    if identity is None:
        raise Refused('an authenticated User identifier is required before service admission')
    if not callable(admission_request):
        raise Refused('the Process Rule admission Request constructor is required')
    if admission_service is None or not callable(getattr(admission_service, 'Invoke', None)):
        raise Refused('the Process Rule admission Service is required')

    registration = _selected_value(selected, 'GetServiceRegistration')
    service_identifier = _selected_value(registration, 'GetServiceIdentifier')
    action_type = _selected_value(registration, 'GetActionType')
    service = _selected_value(selected, 'GetService')
    if service_identifier is None or action_type is None:
        raise Refused('the selected registration lacks its Service identifier or action')
    weight = _selected_value(registration, 'GetWeight')
    try:
        if checked_weight(weight) != service_weight(service):
            raise ValueError('registered weight must match the Service')
    except (TypeError, ValueError) as error:
        raise Refused(f'invalid Service importance: {error}') from error
    invoke = getattr(service, 'Invoke', None)
    if not callable(invoke):
        raise Refused('the selected Process Service does not provide Invoke')

    gate_request = admission_request(request, identity, service_identifier, action_type)
    gate_response, gate_error = _service_result(invoke_service(admission_service, gate_request), 'admission')
    if gate_error is not None:
        return None, gate_error
    admitted = _selected_value(gate_response, 'IsAdmitted')
    if admitted is not True:
        return None, Refused('Process Rule admission did not admit this service call')

    # Invoke the same Service object whose registration facts formed the gate request.
    return _service_result(invoke_service(service, request, weight=weight), 'registered Service')


def _selected_value(value, name):
    getter = getattr(value, name, None)
    if not callable(getter):
        raise Refused(f'{type(value).__name__} does not provide {name}')
    answer = getter()
    if isinstance(answer, tuple) and len(answer) == 2:
        result, error = answer
        if error is not None:
            raise Refused(f'{name} failed: {error}')
        return result
    return answer


def _service_result(answer, boundary):
    if not isinstance(answer, tuple) or len(answer) != 2:
        raise Refused(f'the {boundary} Service must return Response and Error separately')
    return answer


class Input:
    """Standard input that is fetched the first time a run reads it: a call that never reads it never asks for it.

    SOURCE is the text, or a function that returns it (the client's input, which may be a pipe nothing writes to).
    """

    def __init__(self, source) -> None:
        self._source = source
        self._text = io.StringIO(source) if isinstance(source, str) else None
        self._bytes = None

    def _loaded(self) -> io.StringIO:
        if self._text is None:
            self._text = io.StringIO(self._source())
        return self._text

    @property
    def buffer(self) -> io.BytesIO:
        if self._bytes is None:
            self._bytes = io.BytesIO(self._loaded().read().encode('utf-8'))
        return self._bytes

    def isatty(self) -> bool:
        return False

    def __iter__(self):
        return iter(self._loaded())

    def __getattr__(self, name: str):
        if name.startswith('_'):
            raise AttributeError(name)
        return getattr(self._loaded(), name)
