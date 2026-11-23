#!/usr/bin/env python3
# For license and copyright information please see the LEGAL file in the code repository

from __future__ import annotations
from importlib import import_module
import sys
from pathlib import Path
from ..errors.errors import GitFailed
from ._edge import guarded
from ._run import repository_root, run_captured, run_git

def _working_tree_dirty(root: Path) -> bool:
    porcelain = run_captured(['status', '--porcelain', '--untracked-files=normal'], cwd=root)
    return bool(porcelain.stdout.strip())

def cmd_stash(repository: Path, message: str | None) -> None:
    root = repository_root(repository)
    if not _working_tree_dirty(root):
        print('nothing to stash', file=sys.stderr)
        return
    args = ['stash', 'push', '--include-untracked']
    if message:
        args.extend(['-m', message])
    run_git(args, root)
    print('stashed tracked + untracked (not ignored).\nRecover with `git stash pop` / `git stash apply` when ready.\nIgnored paths were not included — commit those if they must survive.', file=sys.stderr)

@guarded
def stash(*, repository: Path, message: str | None = None) -> None:
    cmd_stash(repository, message)

declare = import_module('modules.process.service.primitive.declaration').declare
DECLARATIONS = (
    declare(stash, name='stash', summary='stash tracked+untracked WIP (not ignored); prefer over discard',
            description='Set uncommitted work aside where a later task can get it back.',
            help={'repository': 'the repository to act on, by a folder in it; the folder this runs from is never read', 'message': 'optional stash message'}),
)
