# For license and copyright information please see the LEGAL file in the code repository
"""Migrate Service handler names. Python files require explicit review before writing."""
from __future__ import annotations

import argparse
import ast
import json
import os
import re
from pathlib import Path


def upgrade_python(source: str, *, reviewed: bool = False) -> str:
    if not reviewed:
        return source
    tree = ast.parse(source)
    raw = source.encode('utf-8')
    lines = raw.splitlines(keepends=True)
    offsets = [0]
    for line in lines:
        offsets.append(offsets[-1] + len(line))
    edits: list[tuple[int, int, bytes]] = []
    names = {'Do': 'Invoke', 'do': 'Invoke', 'Process': 'HandleIncoming'}

    def span(node: ast.AST) -> tuple[int, int]:
        return (offsets[node.lineno - 1] + node.col_offset,
                offsets[node.end_lineno - 1] + node.end_col_offset)

    for node in ast.walk(tree):
        if isinstance(node, ast.ClassDef):
            methods = [item for item in node.body if isinstance(item, (ast.FunctionDef, ast.AsyncFunctionDef))]
            method_names = {method.name for method in methods}
            if (len(method_names.intersection({'Do', 'do', 'Invoke'})) > 1 or
                    'Process' in method_names and 'HandleIncoming' in method_names):
                raise ValueError(f'conflicting handler names in {node.name}')
            has_entry = any(method.name in ('Do', 'do', 'Invoke') for method in methods)
            for method in methods:
                if method.name not in names or (method.name == 'Process' and not has_entry):
                    continue
                start = offsets[method.lineno - 1] + method.col_offset
                match = re.match(rb'(?:async[ \t]+)?def[ \t]+(Do|do|Process)\b', raw[start:])
                if match is None:
                    raise ValueError('cannot locate method declaration')
                a, b = match.span(1)
                edits.append((start + a, start + b, names[method.name].encode()))
        elif isinstance(node, ast.Attribute) and node.attr in names:
            _, end = span(node)
            edits.append((end - len(node.attr), end, names[node.attr].encode()))
        elif (isinstance(node, ast.Call) and isinstance(node.func, ast.Name)
              and node.func.id == 'getattr' and len(node.args) >= 2
              and isinstance(node.args[1], ast.Constant) and node.args[1].value in names):
            value = node.args[1]
            a, b = span(value)
            edits.append((a, b, repr(names[value.value]).encode()))
    for start, end, replacement in sorted(edits, reverse=True):
        raw = raw[:start] + replacement + raw[end:]
    result = raw.decode('utf-8')
    ast.parse(result)
    return result


def _mask(source: str) -> str:
    # Preserve offsets while hiding strings and comments from declaration matching.
    pattern = r'"[^"\n]*"|//[^\n]*|/\*[\s\S]*?\*/'
    return re.sub(pattern, lambda match: re.sub(r'[^\r\n]', ' ', match.group()), source)


def upgrade_khayyam(source: str) -> str:
    masked = _mask(source)
    service_import = re.search(
        r'^\s*tp Service in "modules/process/service/protocol/service\.kh"', source, re.MULTILINE)
    handlers_imports = all(path in source for path in (
        'modules/process/request/primitive/req.kh', 'modules/process/response/primitive/res.kh'))
    owners = {'Handlers'} if handlers_imports and re.search(r'\btp\s+Handlers\s+ab\b', masked) else set()
    for match in re.finditer(r'\btp\s+(\w+)\s+ab\s*\{([^{}]*)\}', masked):
        if service_import and re.search(r'\bService\b', match.group(2)):
            owners.add(match.group(1))
    edits = []
    for match in re.finditer(r'\btp[ \t]+(Do|Process)[ \t]+mt[ \t]*\([ \t]*(\w+)[ \t]*\)', masked):
        if match.group(2) in owners:
            start, end = match.span(1)
            edits.append((start, end, {'Do': 'Invoke', 'Process': 'HandleIncoming'}[match.group(1)]))
    for start, end, replacement in reversed(edits):
        source = source[:start] + replacement + source[end:]
    return source


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root', type=Path, default=Path(__file__).resolve().parents[4])
    parser.add_argument('--reviewed-file', action='append', default=[])
    parser.add_argument('--write', action='store_true')
    args = parser.parse_args()
    root = args.root.resolve()
    reviewed = {(root / name).resolve() for name in args.reviewed_file}
    if any(not path.is_relative_to(root) for path in reviewed):
        parser.error('reviewed files must be inside the repository')
    excluded = {'.git', 'node_modules', 'temp', 'build', 'generated', 'vendor', '__pycache__'}
    changes = []
    for folder in ('modules', 'modules-plugable', 'bundles'):
        for directory, directories, filenames in os.walk(root / folder):
            directories[:] = [name for name in directories if name not in excluded]
            for filename in filenames:
                path = Path(directory) / filename
                if path.suffix not in ('.kh', '.py'):
                    continue
                if path.suffix == '.py' and path.resolve() not in reviewed:
                    continue
                before = path.read_bytes()
                source = before.decode('utf-8')
                after = (upgrade_khayyam(source) if path.suffix == '.kh'
                         else upgrade_python(source, reviewed=True)).encode('utf-8')
                if before != after:
                    changes.append((path, before, after))
    if args.write:
        for path, before, _ in changes:
            if path.read_bytes() != before:
                raise RuntimeError(f'source changed: {path}')
        for path, before, after in changes:
            if path.read_bytes() != before:
                raise RuntimeError(f'source changed: {path}')
            path.write_bytes(after)
    print(json.dumps({'written': args.write, 'paths': [str(p.relative_to(root)) for p, _, _ in changes]}, indent=2))


if __name__ == '__main__':
    main()
