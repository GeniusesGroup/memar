#!/usr/bin/env python3
# For license and copyright information please see the LEGAL file in the code repository

from __future__ import annotations
from importlib import import_module
import sys
from pathlib import Path
from ..errors.errors import GitFailed, PathAbsent
from ._edge import guarded
from ._run import in_repo, repository_root, run_captured, run_git

def cmd_undelete(repository: Path, paths: list[Path], source: str) -> None:
    root = repository_root(repository)
    for given in paths:
        path = in_repo(given, root)
        listed = run_captured(['ls-tree', source, '--', path], cwd=root)
        if listed.returncode != 0 or not listed.stdout.strip():
            raise PathAbsent(f'{path} is not in {source}, so there is nothing to bring back')
        state = run_captured(['ls-files', '--stage', '--', path], cwd=root).stdout.strip()
        before = state if state else 'absent from index'
        print(f'recovering {path} from {source} (index was: {before})', file=sys.stderr)
        run_git(['restore', f'--source={source}', '--staged', '--worktree', '--', path], root)
        after = run_captured(['ls-files', '--stage', '--', path], cwd=root).stdout.strip()
        if not after:
            raise GitFailed(f'{path} did not come back into the index')
        print(f'recovered: {after}', file=sys.stderr)
    print('Recovered into the index and the working tree. Nothing was committed, and\nnothing else in the index or the tree was touched.', file=sys.stderr)

@guarded
def undelete(paths: tuple[Path, ...], /, *, repository: Path, from_: str = 'HEAD') -> None:
    cmd_undelete(repository, paths, from_)

declare = import_module('modules.process.service.primitive.declaration').declare
DECLARATIONS = (
    declare(undelete, name='undelete', summary='bring a deleted path back from a commit, into index and worktree',
            description='Bring each deleted or untracked-back PATH back from a commit; it says what it recovered.',
            help={'repository': 'the repository to act on, by a folder in it; the folder this runs from is never read', 'paths': 'paths to bring back, relative to the repository or absolute', 'from_': 'the commit to bring the path back from (default: HEAD)'}),
)
