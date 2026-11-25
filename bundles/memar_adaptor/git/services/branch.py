#!/usr/bin/env python3
# For license and copyright information please see the LEGAL file in the code repository
from __future__ import annotations
from bundles.memar_adaptor.git.errors.errors import GitFailed, GitNotInstalled
from importlib import import_module
_m_git_records = import_module('bundles.memar_adaptor.git.services._git_records')
git_records = _m_git_records
_m_blob_cache = import_module('bundles.memar_adaptor.git.services._blob_cache')
blob_content_cache = _m_blob_cache.blob_content_cache
_m_records_tree_cache = import_module('bundles.memar_adaptor.git.services._records_tree_cache')
records_tree_cache = _m_records_tree_cache.records_tree_cache
_m_memar_location = import_module('bundles.memar.services.location.memar_location')
RECORDS_BRANCH = _m_memar_location.RECORDS_BRANCH
RECORDS_RELATIVE = _m_memar_location.RECORDS_RELATIVE
import shutil
import subprocess
from pathlib import Path
_m_task_location = import_module('modules-plugable.management.task.services.task_location')
same_path = _m_task_location.same_path
GIT_MISSING = '`git` is not on PATH; run the Memar bootstrap for this machine (install.sh / install.ps1), which installs it'
program = _m_memar_location.program
RECORD_VERB = 'git_record'

class RecordRefused(Exception):
    pass

def _git(project: Path, args: list[str], data: bytes | None=None) -> subprocess.CompletedProcess[bytes]:
    found = shutil.which('git')
    if found is None:
        raise GitNotInstalled(f'{GIT_MISSING}')
    return subprocess.run([found, '-C', str(project), *args], input=data, capture_output=True)

def reference(task_id: str) -> str:
    return git_records.reference(task_id)

def folder_on_branch(task_id: str) -> str:
    return git_records.folder_on_branch(task_id)

def is_repository(project: Path) -> bool:
    if not project.is_dir():
        return False
    top = _git(project, ['rev-parse', '--show-toplevel'])
    if top.returncode != 0:
        return False
    return same_path(Path(top.stdout.decode('utf-8', 'replace').strip()), project)

def is_checked_out(project: Path) -> bool:
    head = _git(project, ['symbolic-ref', '-q', 'HEAD']).stdout.decode('utf-8', 'replace').strip()
    return head == f'refs/heads/{RECORDS_BRANCH}'

def exists(project: Path) -> bool:
    return _git(project, ['rev-parse', '--verify', '-q', f'refs/heads/{RECORDS_BRANCH}']).returncode == 0

def _records_tree(project: Path) -> dict[str, dict[str, str]] | None:
    prefix = RECORDS_RELATIVE.as_posix() + '/'

    def load() -> dict[str, dict[str, str]] | None:
        listed = _git(project, ['ls-tree', '-r', '-z', f'refs/heads/{RECORDS_BRANCH}', '--', prefix])
        if listed.returncode != 0:
            return None
        found: dict[str, dict[str, str]] = {}
        for record in filter(None, listed.stdout.decode('utf-8', 'replace').split('\x00')):
            meta, _, path = record.partition('\t')
            fields = meta.split()
            if len(fields) < 3 or fields[1] != 'blob':
                continue
            task_id, _, relative = path.removeprefix(prefix).partition('/')
            if relative:
                found.setdefault(task_id, {})[relative] = fields[2]
        return found

    return records_tree_cache.get_or_load(project, load)

def held(project: Path, task_id: str) -> dict[str, str]:
    tree = _records_tree(project)
    return dict(tree.get(task_id, {})) if tree is not None else {}

def task_ids(project: Path) -> list[str]:
    tree = _records_tree(project)
    return sorted(tree, reverse=True) if tree is not None else []

def _load_blobs(project: Path, blob_ids: list[str]) -> dict[str, bytes]:
    done = _git(project, ['cat-file', '--batch'], ''.join((f'{blob_id}\n' for blob_id in blob_ids)).encode('ascii'))
    if done.returncode != 0:
        return {}
    out, at, found = (done.stdout, 0, {})
    while at < len(out):
        end = out.find(b'\n', at)
        if end < 0:
            break
        header = out[at:end].decode('utf-8', 'replace').split()
        at = end + 1
        if len(header) == 3 and header[1] == 'blob':
            size = int(header[2])
            found[header[0]] = out[at:at + size]
            at += size + 1
    return found

def read_blobs(project: Path, held: dict[str, str]) -> dict[str, bytes]:
    content = blob_content_cache.read(project, held.values(), lambda ids: _load_blobs(project, ids))
    return {name: content[blob_id] for name, blob_id in held.items() if blob_id in content}

def read(project: Path, task_id: str, relative: str) -> bytes | None:
    return read_many(project, task_id, [relative]).get(relative)

def read_many(project: Path, task_id: str, relatives: list[str]) -> dict[str, bytes]:
    available = held(project, task_id)
    return read_blobs(project, {name: available[name] for name in relatives if name in available})

def read_named_of_all(project: Path, names: tuple[str, ...]) -> dict[str, dict[str, bytes]]:
    tree = _records_tree(project)
    if tree is None:
        return {}
    tasks = {task_id: {name: files[name] for name in names if name in files} for task_id, files in tree.items()}
    blobs = sorted({blob for wanted in tasks.values() for blob in wanted.values()})
    content = blob_content_cache.read(project, blobs, lambda ids: _load_blobs(project, ids))
    return {task_id: {name: content[blob] for name, blob in wanted.items() if blob in content} for task_id, wanted in tasks.items()}

def blob_ids(project: Path, files: list[Path]) -> list[str]:
    if not files:
        return []
    listed = ''.join((f'{path}\n' for path in files)).encode('utf-8')
    done = _git(project, ['hash-object', '--no-filters', '--stdin-paths'], listed)
    if done.returncode != 0:
        raise GitFailed(f"git hash-object failed: {done.stderr.decode('utf-8', 'replace').strip()}")
    return done.stdout.decode('utf-8').split()

def record(project: Path, entries: dict[str, Path], replace: list[str], message: str, scratch: Path) -> str:
    manifest, message_file = (scratch / 'manifest.txt', scratch / 'message.txt')
    manifest.write_bytes(''.join((f'{target}\t{source}\n' for target, source in entries.items())).encode('utf-8'))
    message_file.write_bytes(message.encode('utf-8'))
    command = [*program(), RECORD_VERB, '--repository', str(project), '--branch', RECORDS_BRANCH, '--manifest', str(manifest), '-F', str(message_file)]
    replace_file = scratch / 'replace.txt'
    replace_file.write_bytes(''.join((f'{folder}' + chr(10) for folder in replace)).encode('utf-8'))
    command += ['--replace-file', str(replace_file)]
    done = subprocess.run(command, capture_output=True)
    if done.returncode != 0:
        said = (done.stderr or done.stdout).decode('utf-8', 'replace').strip()
        raise RecordRefused(said.removeprefix('error: ') if said else f'git.py {RECORD_VERB} failed with status {done.returncode}')
    tip = done.stdout.decode('utf-8').strip().splitlines()[-1]
    records_tree_cache.invalidate(project)
    return tip
