#!/usr/bin/env python3
# For license and copyright information please see the LEGAL file in the code repository
from __future__ import annotations
from bundles.memar_adaptor.git.errors.errors import EmptyMessage, GitFailed, NotHead, NothingToCommit, ReplacementMalformed
import argparse
import json
import sys
from pathlib import Path
from bundles.memar_adaptor.git.services._index import PrivateIndex, index_entries
from bundles.memar_adaptor.git.services._lock import LOCK_NOTE, lock_deadline, once, patiently, stopped
from bundles.memar_adaptor.git.services._run import plumb, repository_flag, repository_root, run_captured, stderr_of
RECORD_ATTEMPTS = 8

def _manifest_entries(manifest: Path) -> dict[str, Path]:
    try:
        lines = manifest.read_bytes().decode('utf-8-sig').splitlines()
    except (OSError, UnicodeDecodeError) as error:
        raise ReplacementMalformed(f'the manifest {manifest} cannot be read ({error})')
    entries: dict[str, Path] = {}
    for line in filter(None, lines):
        target, separator, source = line.partition('\t')
        if not separator or not target or (not source):
            raise ReplacementMalformed(f'a manifest line is BRANCH-PATH, a tab, SOURCE-FILE, not {line!r}')
        if not _inside_branch(target):
            raise ReplacementMalformed(f'{target!r} is not a path inside the branch: it must be relative, with no empty, `.` or `..` part, no backslash, and no `.git` part')
        path = Path(source)
        if not path.is_file():
            raise ReplacementMalformed(f'the source of {target} is not a file: {source}')
        if '\n' in source:
            raise ReplacementMalformed(f'the source file {source!r} holds a line break in its name and cannot be recorded')
        if target in entries:
            raise ReplacementMalformed(f'the manifest names {target} twice')
        entries[target] = path
    return entries

def _inside_branch(path: str) -> bool:
    return '\\' not in path and (not any((part in ('', '.', '..') or part.lower() == '.git' for part in path.split('/'))))

def folders_to_replace(replace: list[str], replace_file: Path | None) -> list[str]:
    listed = [line.strip().strip('/') for line in replace_file.read_bytes().decode('utf-8').splitlines()] if replace_file is not None else []
    return [*(name.strip('/') for name in replace), *(name for name in listed if name)]

def cmd_record(repository: Path, branch: str, manifest: Path, replace: list[str], message_file: Path, replace_file: Path | None=None, cache_update: bool=False) -> None:
    root = repository_root(repository)
    ref = f'refs/heads/{branch}'
    if run_captured(['check-ref-format', ref], cwd=root).returncode != 0:
        raise ReplacementMalformed(f'{branch!r} is not a branch name git accepts')
    if run_captured(['symbolic-ref', '-q', 'HEAD'], cwd=root).stdout.strip() == ref:
        raise NotHead(f'{branch} is the branch checked out in {root}; moving it would leave the shared index and the working tree behind it. Nothing was written.')
    entries = _manifest_entries(manifest)
    folders = folders_to_replace(replace, replace_file)
    for folder in folders:
        if not _inside_branch(folder):
            raise ReplacementMalformed(f'--replace {folder!r} is not a folder inside the branch')
    if not entries and (not folders):
        raise NothingToCommit('the manifest names no file and nothing is to be replaced; there is nothing to record')
    message = message_file.read_bytes().decode('utf-8').replace('\r\n', '\n').strip()
    if not message:
        raise EmptyMessage(f'{message_file} is empty; a commit needs a message')
    shas: dict[str, str] = {}
    if entries:
        listed = ''.join((f'{path}\n' for path in entries.values()))
        written = plumb(['hash-object', '-w', '--no-filters', '--stdin-paths'], root, data=listed.encode('utf-8'))
        shas = dict(zip(entries, written.splitlines(), strict=True))
    zero = '0' * len(plumb(['hash-object', '--stdin'], root, data=b''))
    author, committer = (plumb(['var', 'GIT_AUTHOR_IDENT'], root), plumb(['var', 'GIT_COMMITTER_IDENT'], root))
    for _ in range(RECORD_ATTEMPTS):
        tip = run_captured(['rev-parse', '--verify', '-q', ref], cwd=root).stdout.strip()
        with PrivateIndex(root) as private:
            if tip:
                plumb(['read-tree', tip], root, env=private)
            gone = [path for folder in folders for path in index_entries([folder], root, private)]
            records = [f'0 {zero}\t{path}' for path in gone]
            records += [f'100644 {sha}\t{path}' for path, sha in shas.items()]
            if records:
                data = ''.join((f'{record}\x00' for record in records)).encode('utf-8')
                plumb(['update-index', '-z', '--add', '--index-info'], root, env=private, data=data)
            tree = plumb(['write-tree'], root, env=private)
        if tip and tree == plumb(['rev-parse', f'{tip}^{{tree}}'], root):
            print(tip)
            if cache_update:
                print('memar-cache-update ' + json.dumps({'entries': shas, 'replace': folders}, separators=(',', ':')))
            print(f'nothing to record: {branch} already holds all of it at {tip[:12]}.', file=sys.stderr)
            return
        if not tip and (not shas):
            raise NothingToCommit(f'{branch} does not exist and the manifest names no file, so there is nothing to make it of')
        parent = f'parent {tip}\n' if tip else ''
        body = f'tree {tree}\n{parent}author {author}\ncommitter {committer}\n\n{message}\n'
        made = plumb(['hash-object', '-t', 'commit', '-w', '--stdin'], root, data=body.encode('utf-8'))
        moved, lock = patiently(['update-ref', '-m', 'bundles/memar_adaptor/git/services/_host_git_cli.py record', ref, made, tip or zero], root, lock_deadline())
        if moved.returncode == 0:
            print(made)
            if cache_update:
                print('memar-cache-update ' + json.dumps({'entries': shas, 'replace': folders}, separators=(',', ':')))
            after = f' on {tip[:12]}' if tip else ', its first commit'
            print(f'recorded {made[:12]} on {branch}{after}. HEAD, the shared index and the working tree were not touched, and nothing was pushed.', file=sys.stderr)
            return
        if lock is not None:
            stopped(f'the commit object {made} was written, but {branch} was not moved: a lock is held.', f'Nothing to undo. {once(lock).capitalize()}, rerun the same command.', moved, lock)
        if run_captured(['rev-parse', '--verify', '-q', ref], cwd=root).stdout.strip() == tip:
            raise GitFailed(f'git update-ref {ref} failed: {stderr_of(moved)}')

def record_bytes(repository: Path, branch: str, entries: dict[str, bytes], replace: list[str], message: str) -> tuple[str, dict[str, str], str]:
    """Record byte contents directly as Git blobs, without a manifest or source files."""
    root = repository_root(repository)
    ref = f'refs/heads/{branch}'
    if run_captured(['check-ref-format', ref], cwd=root).returncode != 0:
        raise ReplacementMalformed(f'{branch!r} is not a branch name git accepts')
    if run_captured(['symbolic-ref', '-q', 'HEAD'], cwd=root).stdout.strip() == ref:
        raise NotHead(f'{branch} is checked out in {root}; moving it would leave the shared index and working tree behind. Nothing was written.')
    if not entries and not replace:
        raise NothingToCommit('no byte content or folder replacement was given')
    for path in entries:
        if not _inside_branch(path):
            raise ReplacementMalformed(f'{path!r} is not a path inside the branch')
    for folder in replace:
        if not _inside_branch(folder):
            raise ReplacementMalformed(f'--replace {folder!r} is not a folder inside the branch')
    message = message.replace('\r\n', '\n').strip()
    if not message:
        raise EmptyMessage('the commit message is empty')

    shas = {
        path: plumb(['hash-object', '-w', '--stdin'], root, data=content)
        for path, content in entries.items()
    }
    zero = '0' * len(plumb(['hash-object', '--stdin'], root, data=b''))
    author, committer = plumb(['var', 'GIT_AUTHOR_IDENT'], root), plumb(['var', 'GIT_COMMITTER_IDENT'], root)
    for _ in range(RECORD_ATTEMPTS):
        tip = run_captured(['rev-parse', '--verify', '-q', ref], cwd=root).stdout.strip()
        with PrivateIndex(root) as private:
            if tip:
                plumb(['read-tree', tip], root, env=private)
            gone = [path for folder in replace for path in index_entries([folder], root, private)]
            records = [f'0 {zero}\t{path}' for path in gone]
            records += [f'100644 {sha}\t{path}' for path, sha in shas.items()]
            if records:
                plumb(['update-index', '-z', '--add', '--index-info'], root, env=private,
                      data=''.join(f'{record}\x00' for record in records).encode('utf-8'))
            tree = plumb(['write-tree'], root, env=private)
        if tip and tree == plumb(['rev-parse', f'{tip}^{{tree}}'], root):
            return tip, shas, tip
        if not tip and not shas:
            raise NothingToCommit(f'{branch} does not exist and there is no content to create it')
        parent = f'parent {tip}\n' if tip else ''
        body = f'tree {tree}\n{parent}author {author}\ncommitter {committer}\n\n{message}\n'
        made = plumb(['hash-object', '-t', 'commit', '-w', '--stdin'], root, data=body.encode('utf-8'))
        moved, lock = patiently(['update-ref', '-m', 'bundles/memar_adaptor/git/services/_record.py record_bytes', ref, made, tip or zero], root, lock_deadline())
        if moved.returncode == 0:
            return made, shas, tip
        if lock is not None:
            stopped(f'the commit object {made} was written, but {branch} was not moved: a lock is held.',
                    f'Nothing to undo. {once(lock).capitalize()}, rerun the same command.', moved, lock)
        if run_captured(['rev-parse', '--verify', '-q', ref], cwd=root).stdout.strip() == tip:
            raise GitFailed(f'git update-ref {ref} failed: {stderr_of(moved)}')
    raise GitFailed(f'{branch} moved under this command {RECORD_ATTEMPTS} times, so nothing was written to it. Rerun it.')
    raise GitFailed(f'{branch} moved under this command {RECORD_ATTEMPTS} times, so nothing was written to it. Rerun it.')

def run(a: argparse.Namespace) -> None:
    cmd_record(a.repository, a.branch, a.manifest, a.replace, a.message_file, a.replace_file, a.cache_update)

HELP = 'commit files onto another branch without touching HEAD, the shared index or the working tree'

def add_parser(sub: argparse._SubParsersAction, help: str=HELP) -> None:
    p_record = sub.add_parser('record', help=help, description=f"Write one commit on the branch BRANCH of the repository, holding the files\nthe manifest lists, and leave HEAD, the shared index, the working tree and\nevery other branch exactly as they are. BRANCH is made, with no parent, if it\ndoes not exist; it may not be the branch checked out. The manifest is a file\nof lines, each BRANCH-PATH, a tab, and SOURCE-FILE: the file's bytes are put\nat that path as they are, with no line-ending or other conversion. Each\n--replace folder is emptied first, so the commit holds that folder as the\nmanifest gives it. A result the branch already holds makes no commit and\nsays so. It prints the branch's tip, never pushes, and never reads the\nfolder it runs from.\n\n{LOCK_NOTE}", formatter_class=argparse.RawDescriptionHelpFormatter)
    repository_flag(p_record)
    p_record.add_argument('--branch', required=True, metavar='NAME', help='the branch to commit on, made if it is missing')
    p_record.add_argument('--manifest', required=True, type=Path, metavar='FILE', help='a file of BRANCH-PATH, a tab, SOURCE-FILE lines, in UTF-8; write it with a file tool')
    p_record.add_argument('--replace', action='append', default=[], metavar='FOLDER', help="a folder of the branch to empty before the manifest's files are put in; may be given more than once")
    p_record.add_argument('--replace-file', type=Path, default=None, metavar='FILE', help='a file of folders of the branch to empty, one per line, in UTF-8; for more folders than a command line holds')
    p_record.add_argument('--cache-update', action='store_true', default=False, help=argparse.SUPPRESS)
    p_record.add_argument('-F', '--message-file', required=True, type=Path, help='the commit message, read from a file (write it with a file tool)')
    p_record.set_defaults(run=run)
