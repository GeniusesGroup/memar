#!/usr/bin/env python3
# For license and copyright information please see the LEGAL file in the code repository
from __future__ import annotations

from modules.process.scheduler.primitive.invocation import service_invocation
from modules.process.scheduler.primitive.weight import Weight_Normal

import ast
import textwrap
from dataclasses import dataclass
from importlib import import_module

_errors = import_module('modules-plugable.process.service.generator-python.errors.errors')
Error_Python_Service_InvalidSource = _errors.Error_Python_Service_InvalidSource
Error_Python_Service_InvalidTarget = _errors.Error_Python_Service_InvalidTarget
Error_Python_Service_InvalidMethodDeclaration = _errors.Error_Python_Service_InvalidMethodDeclaration

SERVICE_IDENTIFIER = 'update-python-service'


@dataclass(frozen=True)
class Update_Python_Service_Response:
    source: str

    def GetUpdatedPythonSource(self) -> str:
        return self.source


def _read_text(value: object, field: str) -> str:
    if isinstance(value, str):
        return value
    for name in ('GetValue', 'GetText', 'GetCharacters', 'ToString'):
        getter = getattr(value, name, None)
        if callable(getter):
            answer = getter()
            if isinstance(answer, str):
                return answer
    raise Error_Python_Service_InvalidSource(f'{field} must be a Python text value')


def _read_target_class_name(value: object) -> str:
    if isinstance(value, str):
        return value
    for name in ('GetValue', 'GetText', 'GetCharacters', 'ToString'):
        getter = getattr(value, name, None)
        if callable(getter):
            answer = getter()
            if isinstance(answer, str):
                return answer
    raise Error_Python_Service_InvalidTarget('target class name must be a Python text value')


def _read_method_declarations(value: object) -> tuple[str, ...]:
    if isinstance(value, (tuple, list)):
        return tuple(_read_text(each, 'method declaration') for each in value)
    length = getattr(value, 'GetLength', None) or getattr(value, 'Length', None)
    get_string = getattr(value, 'GetString', None)
    if callable(length) and callable(get_string):
        count = length()
        if isinstance(count, tuple):
            count, error = count
            if error is not None:
                raise Error_Python_Service_InvalidMethodDeclaration(str(error))
        if type(count) is not int or count < 0:
            raise Error_Python_Service_InvalidMethodDeclaration('method declaration sequence has an invalid length')
        result = []
        for index in range(count):
            answer = get_string(index)
            if isinstance(answer, tuple):
                answer, error = answer
                if error is not None:
                    raise Error_Python_Service_InvalidMethodDeclaration(str(error))
            result.append(_read_text(answer, 'method declaration'))
        return tuple(result)
    raise Error_Python_Service_InvalidMethodDeclaration('required method declarations must be a Strings value')


def _method_from_declaration(source: str) -> ast.FunctionDef:
    try:
        module = ast.parse(textwrap.dedent(source))
    except (SyntaxError, ValueError) as error:
        raise Error_Python_Service_InvalidMethodDeclaration(f'method declaration is not valid Python: {error}') from error
    if len(module.body) != 1 or not isinstance(module.body[0], ast.FunctionDef):
        raise Error_Python_Service_InvalidMethodDeclaration('each declaration must define exactly one synchronous method')
    method = module.body[0]
    if method.decorator_list:
        raise Error_Python_Service_InvalidMethodDeclaration('method declarations must not have decorators')
    positional = (*method.args.posonlyargs, *method.args.args)
    if not positional or positional[0].arg != 'self':
        raise Error_Python_Service_InvalidMethodDeclaration('method declarations must take self as the first parameter')
    return method


def _method_signature(method: ast.FunctionDef) -> tuple[str, str | None]:
    return ast.dump(method.args, include_attributes=False), (
        ast.dump(method.returns, include_attributes=False) if method.returns is not None else None
    )


def _existing_method_matches(existing: ast.stmt, required: ast.FunctionDef) -> bool:
    if not isinstance(existing, ast.FunctionDef):
        return False
    if existing.decorator_list and not (existing.name == 'Invoke' and len(existing.decorator_list) == 1
                                        and isinstance(existing.decorator_list[0], ast.Name)
                                        and existing.decorator_list[0].id == 'service_invocation'):
        return False
    positional = (*existing.args.posonlyargs, *existing.args.args)
    if not positional or positional[0].arg != 'self':
        return False
    return _method_signature(existing) == _method_signature(required)


_instrument_importance = import_module(
    'modules-plugable.process.service.generator-python.services.update-python-service.importance'
).instrument_importance


def update_python_service_source(source: str, class_name: str, method_declarations: tuple[str, ...]) -> str:
    if not isinstance(source, str):
        raise Error_Python_Service_InvalidSource('Python source must be text')
    if not isinstance(class_name, str) or not class_name.isidentifier():
        raise Error_Python_Service_InvalidTarget('target class name must be a Python identifier')
    try:
        tree = ast.parse(source)
    except (SyntaxError, ValueError) as error:
        raise Error_Python_Service_InvalidSource(f'Python source is not parseable: {error}') from error

    targets = [node for node in ast.walk(tree) if isinstance(node, ast.ClassDef) and node.name == class_name]
    if len(targets) != 1:
        raise Error_Python_Service_InvalidTarget(
            f'target class {class_name!r} must occur exactly once in the source')
    target = targets[0]

    required = [_method_from_declaration(declaration) for declaration in method_declarations]
    required_names = [method.name for method in required]
    if len(set(required_names)) != len(required_names):
        raise Error_Python_Service_InvalidMethodDeclaration('required method names must be unique')

    existing_by_name: dict[str, list[ast.stmt]] = {}
    for statement in target.body:
        if isinstance(statement, (ast.FunctionDef, ast.AsyncFunctionDef)):
            existing_by_name.setdefault(statement.name, []).append(statement)

    missing: list[str] = []
    for declaration, method in zip(method_declarations, required):
        found = existing_by_name.get(method.name, ())
        if not found:
            missing.append(textwrap.dedent(declaration).strip('\r\n'))
        elif len(found) != 1 or not _existing_method_matches(found[0], method):
            raise Error_Python_Service_InvalidMethodDeclaration(
                f'existing method {method.name!r} is not a matching plain instance method')

    if not missing:
        return _instrument_importance(source, class_name)

    lines = source.splitlines(keepends=True)
    newline = '\r\n' if '\r\n' in source else '\n'
    class_line = lines[target.lineno - 1]
    class_indent = class_line[:len(class_line) - len(class_line.lstrip(' \t'))]
    first_statement = target.body[0]
    body_line = lines[first_statement.lineno - 1]
    body_indent = body_line[:len(body_line) - len(body_line.lstrip(' \t'))]
    if first_statement.lineno == target.lineno:
        indent = class_indent + '    '
    elif not body_indent.startswith(class_indent) or body_indent == class_indent:
        raise Error_Python_Service_InvalidTarget('target class indentation cannot be determined')
    else:
        indent = body_indent
    generated = []
    for declaration in missing:
        body = textwrap.dedent(declaration).splitlines()
        generated.extend(indent + line if line else '' for line in body)
        generated.append('')
    insertion = target.end_lineno or target.lineno
    prefix = ''.join(lines[:insertion])
    suffix = ''.join(lines[insertion:])
    if prefix and not prefix.endswith(('\n', '\r')):
        prefix += newline
    inserted = newline.join(generated).rstrip() + newline
    if first_statement.lineno == target.lineno:
        inline_line = lines[target.lineno - 1].encode('utf-8')
        header_end = first_statement.col_offset
        suite_end = target.end_col_offset
        header = inline_line[:header_end].decode('utf-8').rstrip()
        suite = inline_line[header_end:suite_end].decode('utf-8')
        trailing = inline_line[suite_end:].decode('utf-8')
        prefix = ''.join(lines[:target.lineno - 1])
        suffix = ''.join(lines[target.lineno:])
        updated = prefix + header + newline + indent + suite + trailing + ('' if trailing.endswith(('\n', '\r')) else newline) + inserted + suffix
    else:
        updated = prefix + inserted + suffix
    try:
        ast.parse(updated)
    except (SyntaxError, ValueError) as error:
        raise Error_Python_Service_InvalidMethodDeclaration(f'generated method declarations are not valid in the target class: {error}') from error
    return _instrument_importance(updated, class_name)


class Update_Python_Service:
    """Pure source transformer; callers own source persistence."""

    def GetServiceIdentifier(self):
        return SERVICE_IDENTIFIER

    def GetTypeIdentifier(self):
        return self.GetServiceIdentifier()

    def summary(self) -> str:
        return 'Update Python Service methods from the required declarations'

    def GetWeight(self):
        return Weight_Normal

    @service_invocation
    def Invoke(self, request: object):
        try:
            source = _read_text(request.GetPythonSource(), 'Python source')
            class_name = _read_target_class_name(request.GetPythonClassName())
            declarations = _read_method_declarations(request.GetRequiredPythonMethodDeclarations())
            updated = update_python_service_source(source, class_name, declarations)
            return Update_Python_Service_Response(updated), None
        except Exception as error:
            return None, error

    def HandleIncoming(self, socket: object, request: object):
        del socket
        return self.Invoke(request)
